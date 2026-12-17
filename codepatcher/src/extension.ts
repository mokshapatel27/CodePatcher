import * as vscode from 'vscode';
import * as http from 'http';
import * as path from 'path';

// ---- Configuration ----
const SERVER_HOST = '127.0.0.1';
const SERVER_PORT = 8000;
const SERVER_PATH = '/analyze';
const PATCH_PATH = '/patch';
const DEBOUNCE_MS = 800; 

interface BanditFinding {
	line: number;
	issue_text: string;
	severity: string;
	confidence: string;
	test_id: string;
	test_name: string;
	tip?: string;
}

interface TransformerResult {
	prediction: string;
	confidence: number;
	threshold_used: number;
}

interface AnalysisResponse {
	bandit_findings: BanditFinding[];
	transformer: TransformerResult;
	detectors_disagree: boolean;
	chunks_analyzed?: number;
	cache_hits?: number;
	elapsed_ms?: number;
}

interface PatchResponse {
	original_code: string;
	patched_code: string;
	model_used: string;
	validation_passed: boolean;
	remaining_bandit_findings: BanditFinding[];
	fallback_used?: boolean;
	fallback_reason?: string | null;
	syntax_ok?: boolean;
	api_preserved?: boolean;
	semgrep_ran?: boolean;
	lines_changed?: number;
	warnings?: string[];
	lessons?: { rule: string; title: string; why: string; avoid: string; bad: string; good: string }[];
}

let diagnosticCollection: vscode.DiagnosticCollection;
let statusBarItem: vscode.StatusBarItem;
// null = unknown yet (no request made since startup), true = reachable, false = unreachable.
// Tracking this lets us notify only on CHANGE of state, not on every failed request.
let serverReachable: boolean | null = null;
const debounceTimers = new Map<string, ReturnType<typeof setTimeout>>();

// Caches the latest Bandit findings per document (keyed by URI string) so the
// "Fix with CodePatcher" code action can look up the FULL Finding object for
// a given diagnostic — /analyze's response has everything /patch needs, but
// a vscode.Diagnostic can only carry a short code/message, not the full object.
const findingsByDocument = new Map<string, BanditFinding[]>();

// Latest analysis request number per document. A response is only applied if it belongs to
// the newest request AND the document has not been edited since the request was sent —
// otherwise old results (with old line numbers) would overwrite fresh ones.
const analysisSeq = new Map<string, number>();

// Bandit rules that only say "this module is imported" (B401-B415). They are informational:
// there is nothing to patch, so no "Fix with CodePatcher" action is offered for them.
const NON_FIXABLE_RULE = /^B4(0[1-9]|1[0-5])$/;
function isFixable(finding: BanditFinding): boolean {
	return !NON_FIXABLE_RULE.test(finding.test_id);
}

export function activate(context: vscode.ExtensionContext) {
	console.log('CodePatcher: activate() called — extension is starting.');

	diagnosticCollection = vscode.languages.createDiagnosticCollection('codepatcher');
	context.subscriptions.push(diagnosticCollection);

	statusBarItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
	statusBarItem.text = '$(sync~spin) CodePatcher: connecting...';
	statusBarItem.tooltip = 'CodePatcher is starting up.';
	statusBarItem.show();
	context.subscriptions.push(statusBarItem);

	const helloWorld = vscode.commands.registerCommand('codepatcher.helloWorld', () => {
		vscode.window.showInformationMessage('Hello World from CodePatcher!');
	});
	context.subscriptions.push(helloWorld);

	context.subscriptions.push(
		vscode.languages.registerCodeActionsProvider(
			{ language: 'python' },
			new PatchCodeActionProvider(),
			{ providedCodeActionKinds: [vscode.CodeActionKind.QuickFix] }
		)
	);

	context.subscriptions.push(
		vscode.commands.registerCommand(
			'codepatcher.applyPatch',
			(document: vscode.TextDocument, finding: BanditFinding) => applyPatch(document, [finding])
		)
	);

	context.subscriptions.push(
		vscode.commands.registerCommand(
			'codepatcher.applyPatchAll',
			(document: vscode.TextDocument) => {
				const all = (findingsByDocument.get(document.uri.toString()) ?? []).filter(isFixable);
				return applyPatch(document, all);
			}
		)
	);

	context.subscriptions.push(
		vscode.commands.registerCommand('codepatcher.scanWorkspace', () => scanWorkspace())
	);

	context.subscriptions.push(
		vscode.workspace.onDidChangeTextDocument((event) => {
			// Keep the existing markers glued to their code while the user types, instead of
			// leaving them on stale line numbers until the next analysis finishes.
			shiftDiagnosticsForEdit(event);
			scheduleAnalysis(event.document);
		})
	);

	context.subscriptions.push(
		vscode.workspace.onDidOpenTextDocument((document) => {
			scheduleAnalysis(document, /* immediate */ true);
		})
	);

	context.subscriptions.push(
		vscode.workspace.onDidCloseTextDocument((document) => {
			diagnosticCollection.delete(document.uri);
			findingsByDocument.delete(document.uri.toString());
			analysisSeq.delete(document.uri.toString());
			const key = document.uri.toString();
			const timer = debounceTimers.get(key);
			if (timer) {
				clearTimeout(timer);
				debounceTimers.delete(key);
			}
		})
	);

	vscode.workspace.textDocuments.forEach((document) => {
		scheduleAnalysis(document, /* immediate */ true);
	});
}

function scheduleAnalysis(document: vscode.TextDocument, immediate = false) {
	if (document.languageId !== 'python') {
		return;
	}

	const key = document.uri.toString();
	const existingTimer = debounceTimers.get(key);
	if (existingTimer) {
		clearTimeout(existingTimer);
	}

	if (immediate) {
		void runAnalysis(document);
		return;
	}

	const timer = setTimeout(() => {
		void runAnalysis(document);
		debounceTimers.delete(key);
	}, DEBOUNCE_MS);

	debounceTimers.set(key, timer);
}

async function runAnalysis(document: vscode.TextDocument) {
	const key = document.uri.toString();
	const code = document.getText();

	if (code.trim().length === 0) {
		diagnosticCollection.set(document.uri, []);
		findingsByDocument.set(key, []);
		return;
	}

	const versionAtRequest = document.version;
	const seq = (analysisSeq.get(key) ?? 0) + 1;
	analysisSeq.set(key, seq);

	try {
		const data = await postAnalyze(code);
		setServerStatus(true);

		// Stale response: the user kept typing, or a newer request was sent. Drop it —
		// the edit that made it stale already scheduled a fresh analysis.
		if (document.isClosed || document.version !== versionAtRequest || analysisSeq.get(key) !== seq) {
			return;
		}

		findingsByDocument.set(key, data.bandit_findings);

		const diagnostics: vscode.Diagnostic[] = [];

		for (const finding of data.bandit_findings) {
			diagnostics.push(toBanditDiagnostic(document, finding));
		}

		if (data.transformer.prediction === 'vulnerable') {
			diagnostics.push(toTransformerDiagnostic(document, data.transformer, data.detectors_disagree));
		}

		diagnosticCollection.set(document.uri, diagnostics);
	} catch (err) {
		console.error('CodePatcher: could not reach detection server.', err);
		setServerStatus(false);
	}
}

/**
 * Moves existing diagnostics (and the cached findings used by the quick-fix lookup) so they
 * follow their code when lines are inserted/deleted above them. A diagnostic whose own line
 * is replaced by a multi-line edit is dropped; the next analysis brings it back.
 * All changes in one event are expressed in pre-edit coordinates, so each diagnostic is
 * mapped against the full set of changes at once.
 */
function shiftDiagnosticsForEdit(event: vscode.TextDocumentChangeEvent) {
	const doc = event.document;
	if (doc.languageId !== 'python' || event.contentChanges.length === 0) {
		return;
	}
	const key = doc.uri.toString();
	const current = diagnosticCollection.get(doc.uri);
	if (!current || current.length === 0) {
		return;
	}

	const mapLine = (line: number): number | null => {
		let shift = 0;
		for (const c of event.contentChanges) {
			const multiLine = c.range.start.line !== c.range.end.line || c.text.includes('\n');
			const delta = (c.text.split('\n').length - 1) - (c.range.end.line - c.range.start.line);
			if (c.range.end.line < line) {
				shift += delta;
			} else if (c.range.start.line <= line && line <= c.range.end.line && multiLine) {
				return null;
			}
		}
		return line + shift;
	};

	const moved: vscode.Diagnostic[] = [];
	for (const d of current) {
		const newLine = mapLine(d.range.start.line);
		if (newLine === null || newLine < 0 || newLine >= doc.lineCount) {
			continue;
		}
		const range = new vscode.Range(newLine, d.range.start.character, newLine, d.range.end.character);
		const copy = new vscode.Diagnostic(range, d.message, d.severity);
		copy.source = d.source;
		copy.code = d.code;
		moved.push(copy);
	}
	diagnosticCollection.set(doc.uri, moved);

	const findings = findingsByDocument.get(key) ?? [];
	const keptFindings: BanditFinding[] = [];
	for (const f of findings) {
		const newLine0 = mapLine(f.line - 1);
		if (newLine0 !== null && newLine0 >= 0) {
			keptFindings.push({ ...f, line: newLine0 + 1 });
		}
	}
	findingsByDocument.set(key, keptFindings);
}

/**
 * Updates the status bar to reflect whether the detection server is
 * reachable, and shows a one-time notification ONLY when the state
 * actually changes (not on every failed request, which would spam
 * a popup every 800ms while the server is down).
 */
function setServerStatus(reachable: boolean) {
	const wasReachable = serverReachable;
	serverReachable = reachable;

	if (reachable) {
		statusBarItem.text = '$(shield) CodePatcher: active';
		statusBarItem.tooltip = 'Connected to the detection server — scanning Python files in real time.';
		statusBarItem.backgroundColor = undefined;

		if (wasReachable === false) {
			vscode.window.showInformationMessage('CodePatcher: reconnected to the detection server.');
		}
	} else {
		statusBarItem.text = '$(warning) CodePatcher: server offline';
		statusBarItem.tooltip =
			`Cannot reach the detection server at http://${SERVER_HOST}:${SERVER_PORT} — vulnerability scanning is paused. Make sure uvicorn is running.`;
		statusBarItem.backgroundColor = new vscode.ThemeColor('statusBarItem.errorBackground');

		// Notify on the FIRST failure (wasReachable was true or unknown),
		// but not on repeated failures while already known to be down.
		if (wasReachable === true || wasReachable === null) {
			vscode.window.showWarningMessage(
				`CodePatcher: cannot reach the detection server at http://${SERVER_HOST}:${SERVER_PORT}. ` +
				'Vulnerability scanning is paused until the server is running again.'
			);
		}
	}
}

function postAnalyze(code: string): Promise<AnalysisResponse> {
	return new Promise((resolve, reject) => {
		const payload = JSON.stringify({ code, filename: 'snippet.py' });

		const req = http.request(
			{
				host: SERVER_HOST,
				port: SERVER_PORT,
				path: SERVER_PATH,
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
					'Content-Length': Buffer.byteLength(payload),
				},
			},
			(res) => {
				let body = '';
				res.on('data', (chunk) => (body += chunk));
				res.on('end', () => {
					if (res.statusCode && res.statusCode >= 200 && res.statusCode < 300) {
						try {
							resolve(JSON.parse(body) as AnalysisResponse);
						} catch (parseErr) {
							reject(parseErr);
						}
					} else {
						reject(new Error(`Server responded with ${res.statusCode}: ${body}`));
					}
				});
			}
		);

		req.on('error', (err) => reject(err));
		req.write(payload);
		req.end();
	});
}

// Same request/response pattern as postAnalyze, pointed at /patch instead.
function postPatch(code: string, findings: BanditFinding[], filename: string): Promise<PatchResponse> {
	return new Promise((resolve, reject) => {
		// one finding -> single mode, several -> multi mode (fixed together in ONE model call)
		const payload = JSON.stringify(
			findings.length === 1 ? { code, finding: findings[0], filename } : { code, findings, filename }
		);

		const req = http.request(
			{
				host: SERVER_HOST,
				port: SERVER_PORT,
				path: PATCH_PATH,
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
					'Content-Length': Buffer.byteLength(payload),
				},
			},
			(res) => {
				let body = '';
				res.on('data', (chunk) => (body += chunk));
				res.on('end', () => {
					if (res.statusCode && res.statusCode >= 200 && res.statusCode < 300) {
						try {
							resolve(JSON.parse(body) as PatchResponse);
						} catch (parseErr) {
							reject(parseErr);
						}
					} else {
						reject(new Error(`Server responded with ${res.statusCode}: ${body}`));
					}
				});
			}
		);

		req.on('error', (err) => reject(err));
		req.write(payload);
		req.end();
	});
}

function toBanditDiagnostic(document: vscode.TextDocument, finding: BanditFinding): vscode.Diagnostic {
	const lineIndex = Math.max(0, finding.line - 1);
	const line = document.lineAt(Math.min(lineIndex, document.lineCount - 1));

	const range = new vscode.Range(
		lineIndex,
		line.firstNonWhitespaceCharacterIndex,
		lineIndex,
		line.range.end.character
	);

	const diagnostic = new vscode.Diagnostic(
		range,
		`[${finding.test_id}] ${finding.issue_text} (confidence: ${finding.confidence})` +
			(finding.tip ? `\nAvoid it next time: ${finding.tip}` : ''),
		severityToDiagnosticSeverity(finding.severity)
	);
	diagnostic.source = 'CodePatcher (Bandit)';
	diagnostic.code = finding.test_id;
	return diagnostic;
}

function toTransformerDiagnostic(
	document: vscode.TextDocument,
	result: TransformerResult,
	disagrees: boolean
): vscode.Diagnostic {
	const line = document.lineAt(0);
	const range = new vscode.Range(0, 0, 0, line.range.end.character);

	const confidencePct = Math.round(result.confidence * 100);
	const agreementNote = disagrees
		? ' — Bandit did NOT flag this file; disagreement between detectors.'
		: ' — Bandit agrees.';

	const diagnostic = new vscode.Diagnostic(
		range,
		`ML model flags this file as potentially vulnerable (confidence: ${confidencePct}%)${agreementNote}`,
		vscode.DiagnosticSeverity.Warning
	);
	diagnostic.source = 'CodePatcher (Transformer)';
	return diagnostic;
}

function severityToDiagnosticSeverity(severity: string): vscode.DiagnosticSeverity {
	switch (severity.toUpperCase()) {
		case 'HIGH':
			return vscode.DiagnosticSeverity.Error;
		case 'MEDIUM':
			return vscode.DiagnosticSeverity.Warning;
		default:
			return vscode.DiagnosticSeverity.Information;
	}
}

// Offers a "Fix with CodePatcher" quick fix on each fixable Bandit diagnostic, plus a
// "Fix all" action when several fixable issues exist. Looks up the full Finding from
// findingsByDocument using the diagnostic's test_id + line, since a vscode.Diagnostic
// can't carry the full object.
class PatchCodeActionProvider implements vscode.CodeActionProvider {
	provideCodeActions(
		document: vscode.TextDocument,
		_range: vscode.Range,
		context: vscode.CodeActionContext
	): vscode.CodeAction[] {
		const findings = findingsByDocument.get(document.uri.toString()) ?? [];
		const fixable = findings.filter(isFixable);
		const actions: vscode.CodeAction[] = [];

		for (const diagnostic of context.diagnostics) {
			if (diagnostic.source !== 'CodePatcher (Bandit)') {
				continue;
			}

			const lineNumber = diagnostic.range.start.line + 1; // Finding.line is 1-indexed
			const finding = findings.find(
				(f) => f.test_id === diagnostic.code && f.line === lineNumber
			);
			if (!finding || !isFixable(finding)) {
				continue;
			}

			const action = new vscode.CodeAction(
				`Fix with CodePatcher (${finding.test_id})`,
				vscode.CodeActionKind.QuickFix
			);
			action.diagnostics = [diagnostic];      
			action.isPreferred = true;
			action.command = {
				command: 'codepatcher.applyPatch',
				title: 'Fix with CodePatcher',
				arguments: [document, finding],
			};
			actions.push(action);

			if (fixable.length > 1) {
				const all = new vscode.CodeAction(
					`Fix all ${fixable.length} issues with CodePatcher`,
					vscode.CodeActionKind.QuickFix
				);
				all.diagnostics = [diagnostic];
				all.command = {
					command: 'codepatcher.applyPatchAll',
					title: 'Fix all issues with CodePatcher',
					arguments: [document],
				};
				actions.push(all);
			}
		}

		return actions;
	}
}

// Turns "Server responded with 503: {"detail":"..."}" into a readable sentence.
function friendlyError(err: unknown): string {
	const text = String(err instanceof Error ? err.message : err);
	const jsonStart = text.indexOf('{');
	if (jsonStart >= 0) {
		try {
			const parsed = JSON.parse(text.slice(jsonStart));
			if (typeof parsed.detail === 'string') {
				if (parsed.detail.startsWith('All models unavailable')) {
					return 'none of the AI models could be reached (check the API keys / quota of GPT-4.1, Gemini and Groq).';
				}
				return parsed.detail.slice(0, 300);
			}
		} catch {
			// fall through to the raw text
		}
	}
	if (text.includes('ECONNREFUSED')) {
		return 'the detection server is not running.';
	}
	return text.slice(0, 300);
}

// Calls /patch for the given finding(s), shows the result with the validation outcome, and —
// only after explicit confirmation — replaces the document content with the patched code.
// Never auto-applies: a human always reviews first.
async function applyPatch(document: vscode.TextDocument, findings: BanditFinding[]) {
	if (findings.length === 0) {
		vscode.window.showInformationMessage('CodePatcher: nothing to fix in this file.');
		return;
	}

	const code = document.getText();
	const versionAtRequest = document.version;
	const label = findings.length === 1 ? findings[0].test_id : `${findings.length} issues`;
	const filename = path.basename(document.fileName) || 'snippet.py';

	const result = await vscode.window.withProgress(
		{ location: vscode.ProgressLocation.Notification, title: `CodePatcher: generating fix for ${label}...` },
		async () => {
			try {
				return await postPatch(code, findings, filename);
			} catch (err) {
				vscode.window.showErrorMessage(`CodePatcher: could not generate a fix — ${friendlyError(err)}`);
				return undefined;
			}
		}
	);
	if (!result) {
		return;
	}

	const warnings = result.warnings ?? [];
	const headline = result.validation_passed
		? `Validation passed: the targeted issue(s) are gone and the code is still valid Python.`
		: `Validation FAILED — review this fix carefully before applying.`;
	const detailLines = [
		`Model: ${result.model_used}` + (result.fallback_used ? ' (fallback — the first choice was unavailable)' : ''),
		headline,
		...(result.lines_changed !== undefined ? [`Lines changed: ${result.lines_changed}`] : []),
		...warnings.map((w) => `• ${w}`),
	];

	const applyLabel = result.validation_passed ? 'Apply' : 'Apply Anyway';
	const lessons = result.lessons ?? [];
	const lessonLines = lessons.map((l) => `Avoid it next time (${l.rule}): ${l.avoid}`);
	const fullDetail = [...detailLines, ...(lessonLines.length ? ['', ...lessonLines] : [])].join('\n');
	const buttons = lessons.length ? ['Show Diff', 'Why is this risky?', applyLabel] : ['Show Diff', applyLabel];
	let choice: string | undefined = await vscode.window.showInformationMessage(
		`CodePatcher: fix generated for ${label}.`,
		{ modal: true, detail: fullDetail },
		...buttons
	);

	// 'Why is this risky?' opens the explanation next to the code, then asks again.
	while (choice === 'Why is this risky?') {
		await showLessons(lessons);
		choice = await vscode.window.showInformationMessage(
			'CodePatcher: read the note, then choose what to do with the fix.',
			'Show Diff',
			applyLabel,
			'Discard'
		);
	}

	if (choice === 'Show Diff') {
		await showPatchDiff(document, result.patched_code);
		// after reviewing the diff the user can apply from here (no need to re-run the fix)
		choice = await vscode.window.showInformationMessage(
			'CodePatcher: review the diff, then apply or discard the fix.',
			applyLabel,
			'Discard'
		);
	}

	if (choice === applyLabel) {
		if (document.isClosed || document.version !== versionAtRequest) {
			vscode.window.showWarningMessage(
				'CodePatcher: the file changed while the fix was being generated, so it was not applied. Run the fix again.'
			);
			return;
		}
		const edit = new vscode.WorkspaceEdit();
		const fullRange = new vscode.Range(
			document.positionAt(0),
			document.positionAt(document.getText().length)
		);
		edit.replace(document.uri, fullRange, result.patched_code);
		await vscode.workspace.applyEdit(edit);
		vscode.window.showInformationMessage('CodePatcher: patch applied. You can undo it with Ctrl+Z.');
	}
	// 'Discard' or dismissed: do nothing.
}

async function showLessons(lessons: NonNullable<PatchResponse['lessons']>) {
	const md = lessons
		.map((l) => [
			`# ${l.title} (${l.rule})`, '',
			'**Why it is dangerous**', '', l.why, '',
			'**How to avoid it next time**', '', l.avoid, '',
			...(l.bad ? ['**Risky**', '', '```python', l.bad, '```', '', '**Safer**', '', '```python', l.good, '```', ''] : []),
		].join('\n'))
		.join('\n---\n\n');
	const doc = await vscode.workspace.openTextDocument({ content: md, language: 'markdown' });
	await vscode.window.showTextDocument(doc, { viewColumn: vscode.ViewColumn.Beside, preview: true });
	await vscode.commands.executeCommand('markdown.showPreview');
}

async function showPatchDiff(document: vscode.TextDocument, patchedCode: string) {
	// A fresh untitled document every time, so repeated diffs never stack up old content.
	const patchedDoc = await vscode.workspace.openTextDocument({ content: patchedCode, language: 'python' });
	await vscode.commands.executeCommand(
		'vscode.diff',
		document.uri,
		patchedDoc.uri,
		`${path.basename(document.fileName)} ↔ CodePatcher suggested fix`
	);
}

export function deactivate() {
	debounceTimers.forEach((timer) => clearTimeout(timer));
	debounceTimers.clear();
}

// ======================================================================================
// Workspace scan: analyse every .py file in the open folder and show one results table.
// ======================================================================================
const SCAN_PATH = '/scan';
const SCAN_BATCH_FILES = 8;           // files per request (keeps each request fast and small)
const SCAN_MAX_FILES = 400;
const SCAN_MAX_FILE_BYTES = 300 * 1024;
const SCAN_EXCLUDE =
	'{**/node_modules/**,**/.git/**,**/venv/**,**/.venv/**,**/env/**,**/site-packages/**,**/__pycache__/**,**/build/**,**/dist/**,**/.tox/**}';

interface ScanIssue { line: number; test_id: string; severity: string; issue_text: string; }
interface ScanFileResult {
	path: string; lines: number; verdict: string; ml_probability: number;
	high: number; medium: number; low: number; issues: ScanIssue[];
	chunks: number; elapsed_ms: number; error?: string | null;
}
interface ScanResponse { results: ScanFileResult[]; elapsed_ms: number; }

function postScan(files: { path: string; code: string }[]): Promise<ScanResponse> {
	return new Promise((resolve, reject) => {
		const payload = JSON.stringify({ files });
		const req = http.request(
			{
				host: SERVER_HOST, port: SERVER_PORT, path: SCAN_PATH, method: 'POST',
				headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(payload) },
			},
			(res) => {
				let body = '';
				res.on('data', (chunk) => (body += chunk));
				res.on('end', () => {
					if (res.statusCode && res.statusCode >= 200 && res.statusCode < 300) {
						try { resolve(JSON.parse(body) as ScanResponse); } catch (e) { reject(e); }
					} else {
						reject(new Error(`Server responded with ${res.statusCode}: ${body}`));
					}
				});
			}
		);
		req.on('error', (err) => reject(err));
		req.write(payload);
		req.end();
	});
}

async function scanWorkspace() {
	if (!vscode.workspace.workspaceFolders || vscode.workspace.workspaceFolders.length === 0) {
		vscode.window.showWarningMessage('CodePatcher: open a folder first (File > Open Folder), then run the scan.');
		return;
	}

	const uris = await vscode.workspace.findFiles('**/*.py', SCAN_EXCLUDE, SCAN_MAX_FILES + 1);
	if (uris.length === 0) {
		vscode.window.showInformationMessage('CodePatcher: no Python files found in this folder.');
		return;
	}
	const truncated = uris.length > SCAN_MAX_FILES;
	const targets = uris.slice(0, SCAN_MAX_FILES);
	const uriByPath = new Map<string, vscode.Uri>();

	try {
		const all: ScanFileResult[] = [];
		let skipped = 0;
		const t0 = Date.now();

		await vscode.window.withProgress(
			{ location: vscode.ProgressLocation.Notification, title: 'CodePatcher: scanning workspace', cancellable: true },
			async (progress, token) => {
				for (let i = 0; i < targets.length; i += SCAN_BATCH_FILES) {
					if (token.isCancellationRequested) { break; }
					const batch: { path: string; code: string }[] = [];
					for (const uri of targets.slice(i, i + SCAN_BATCH_FILES)) {
						try {
							// use the editor text when the file is open (unsaved edits count), otherwise read from disk
							const open = vscode.workspace.textDocuments.find((d) => d.uri.toString() === uri.toString());
							let code: string;
							if (open) {
								code = open.getText();
							} else {
								const bytes = await vscode.workspace.fs.readFile(uri);
								if (bytes.byteLength > SCAN_MAX_FILE_BYTES) { skipped++; continue; }
								code = Buffer.from(bytes).toString('utf8');
							}
							const rel = vscode.workspace.asRelativePath(uri, false);
							uriByPath.set(rel, uri);
							batch.push({ path: rel, code });
						} catch {
							skipped++;
						}
					}
					if (batch.length > 0) {
						const res = await postScan(batch);
						all.push(...res.results);
					}
					progress.report({
						message: `${Math.min(i + SCAN_BATCH_FILES, targets.length)} / ${targets.length} files`,
						increment: (SCAN_BATCH_FILES / targets.length) * 100,
					});
				}
			}
		);

		setServerStatus(true);
		showScanReport(all, uriByPath, Date.now() - t0, skipped, truncated);
	} catch (err) {
		setServerStatus(false);
		vscode.window.showErrorMessage(`CodePatcher scan failed: ${friendlyError(err)}`);
	}
}

function escapeHtml(text: string): string {
	return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function showScanReport(
	results: ScanFileResult[], uriByPath: Map<string, vscode.Uri>, ms: number, skipped: number, truncated: boolean
) {
	const sorted = [...results].sort(
		(a, b) => b.high - a.high || b.medium - a.medium || b.low - a.low || b.ml_probability - a.ml_probability
	);
	const vulnerable = results.filter((r) => r.verdict === 'vulnerable').length;
	const sum = (k: 'high' | 'medium' | 'low') => results.reduce((n, r) => n + r[k], 0);
	const totalLines = results.reduce((n, r) => n + r.lines, 0);
	const failed = results.filter((r) => r.error).length;

	const rows = sorted.map((r, idx) => {
		const issues = r.issues
			.map((i) => `<li><a href="#" data-path="${escapeHtml(r.path)}" data-line="${i.line}">line ${i.line}</a> ` +
				`<b>${escapeHtml(i.test_id)}</b> <span class="sev ${i.severity.toLowerCase()}">${escapeHtml(i.severity)}</span> ` +
				`${escapeHtml(i.issue_text)}</li>`)
			.join('');
		const verdict = r.error
			? `<span class="pill err">error</span>`
			: `<span class="pill ${r.verdict}">${r.verdict}</span>`;
		return `<tr class="file" data-idx="${idx}">
			<td><a href="#" data-path="${escapeHtml(r.path)}" data-line="1">${escapeHtml(r.path)}</a></td>
			<td>${verdict}</td>
			<td class="n high">${r.high || ''}</td><td class="n medium">${r.medium || ''}</td><td class="n low">${r.low || ''}</td>
			<td class="n">${Math.round(r.ml_probability * 100)}%</td><td class="n">${r.lines}</td></tr>` +
			(r.error ? `<tr class="detail"><td colspan="7">${escapeHtml(r.error)}</td></tr>`
				: issues ? `<tr class="detail"><td colspan="7"><ul>${issues}</ul></td></tr>` : '');
	}).join('');

	const panel = vscode.window.createWebviewPanel(
		'codepatcherScan', 'CodePatcher: Workspace scan', vscode.ViewColumn.Beside, { enableScripts: true }
	);
	const nonce = Math.random().toString(36).slice(2);
	panel.webview.html = `<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-${nonce}';">
<style>
body{font-family:var(--vscode-font-family);color:var(--vscode-foreground);padding:12px 16px}
h2{margin:0 0 4px}.sub{opacity:.75;margin-bottom:14px}
.cards{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}
.card{border:1px solid var(--vscode-panel-border);border-radius:6px;padding:8px 14px;min-width:90px}
.card b{display:block;font-size:20px}.card span{opacity:.75;font-size:12px}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:5px 8px;border-bottom:1px solid var(--vscode-panel-border)}
th{font-weight:600;opacity:.8}.n{text-align:right}
.pill{padding:1px 8px;border-radius:10px;font-size:12px}
.pill.vulnerable{background:#c0392b33;color:#e74c3c}.pill.safe{background:#27ae6033;color:#2ecc71}.pill.err{background:#f39c1233;color:#f39c12}
.high{color:#e74c3c}.medium{color:#e6a23c}.low{color:#9aa0a6}
a{color:var(--vscode-textLink-foreground);text-decoration:none}a:hover{text-decoration:underline}
tr.detail td{padding:2px 8px 8px 24px;font-size:12px;opacity:.9}tr.detail ul{margin:0;padding-left:16px}
.sev{font-size:11px}
</style></head><body>
<h2>Workspace scan</h2>
<div class="sub">${results.length} Python files, ${totalLines.toLocaleString()} lines scanned in ${(ms / 1000).toFixed(1)} s` +
	`${skipped ? ` &middot; ${skipped} skipped (too large / unreadable)` : ''}` +
	`${truncated ? ` &middot; only the first ${SCAN_MAX_FILES} files were scanned` : ''}` +
	`${failed ? ` &middot; ${failed} could not be analysed` : ''}</div>           
<div class="cards">
<div class="card"><b>${vulnerable}</b><span>files flagged</span></div>
<div class="card"><b class="high">${sum('high')}</b><span>High</span></div>
<div class="card"><b class="medium">${sum('medium')}</b><span>Medium</span></div>
<div class="card"><b class="low">${sum('low')}</b><span>Low</span></div>
</div>
<table><thead><tr><th>File</th><th>Verdict</th><th class="n">High</th><th class="n">Med</th><th class="n">Low</th><th class="n">ML score</th><th class="n">Lines</th></tr></thead>
<tbody>${rows}</tbody></table>
<p class="sub" style="margin-top:14px">Click a file or a line to open it, then use the lightbulb to fix. "ML score" is the transformer's probability that the file is vulnerable (best chunk).</p>
<script nonce="${nonce}">
const vscodeApi = acquireVsCodeApi();
document.addEventListener('click', (e) => {
  const a = e.target.closest('a[data-path]');
  if (!a) return;
  e.preventDefault();
  vscodeApi.postMessage({ path: a.dataset.path, line: Number(a.dataset.line) });
});
</script></body></html>`;

	panel.webview.onDidReceiveMessage(async (msg: { path: string; line: number }) => {
		const uri = uriByPath.get(msg.path);
		if (!uri) { return; }
		const doc = await vscode.workspace.openTextDocument(uri);
		const pos = new vscode.Position(Math.max(0, msg.line - 1), 0);
		await vscode.window.showTextDocument(doc, { selection: new vscode.Range(pos, pos), viewColumn: vscode.ViewColumn.One });
	});
}



   