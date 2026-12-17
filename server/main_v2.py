"""
SecuTransformer / CodePatcher — Detection Server (v2: Dual Detector)
------------------------------------------------------------------------
Adds the fine-tuned UniXcoder classifier (saved_model_v4_unixcoder_15ep) alongside
Bandit. Both detectors run on every request; the response includes
both results so the extension can show Bandit's findings AND the
transformer's prediction, and flag when they disagree — this is the
project's "Dual Detector" feature made real.

The model loads ONCE at server startup (not per-request) for speed.

Run with:
    uvicorn main_v2:app --reload --port 8000
"""

import ast
import hashlib
import re
import json
import os
import subprocess
import tempfile
import threading
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor

import torch
from fastapi import FastAPI, HTTPException
from google import genai
from openai import OpenAI
from pydantic import BaseModel, model_validator
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from fast_analysis import ChunkScorer, chunk_code
from patch_checks import extract_code, unresolved_by_rule, validate_patch
from patch_regions import patch_by_regions
from vuln_lessons import lesson as lesson_dict, lesson_markdown, tip as lesson_tip
from workspace_scan import scan_files

# Files longer than this are patched block-by-block (an LLM cannot re-type a whole big file:
# its reply gets cut off at the output-token limit).
REGION_PATCH_MIN_LINES = 150

# ---- Config ----
# Path to the trained model, relative to where this server runs from.
# Adjust if your folder layout differs.
# Which trained model to load. Default = the original v4 model. To try another one WITHOUT editing code,
# set CODEPATCHER_MODEL before starting the server, e.g. (PowerShell):
#     $env:CODEPATCHER_MODEL = "saved_model_v6"
# and remove it again (Remove-Item Env:CODEPATCHER_MODEL) to go back to v4.
_TRAINING_DIR = "../codepatcher/datasets/training/"
MODEL_DIR = _TRAINING_DIR + os.environ.get("CODEPATCHER_MODEL", "saved_model_v7")
MAX_LENGTH = 512

# Decision threshold for the transformer's "vulnerable" prediction.
# It is read from threshold.json inside the model folder (written by training, chosen on the
# validation split), so each model uses its own value: v4 = 0.35, v6 = 0.25.
# CODEPATCHER_THRESHOLD overrides it; 0.35 is only the fallback if the file is missing.
def _load_threshold(model_dir: str) -> float:
    env = os.environ.get("CODEPATCHER_THRESHOLD")
    if env:
        return float(env)
    try:
        with open(os.path.join(model_dir, "threshold.json"), encoding="utf-8") as f:
            return float(json.load(f)["threshold"])
    except Exception:
        return 0.35

THRESHOLD = _load_threshold(MODEL_DIR)

# ---- Patch pipeline config ----
# Three model options are supported: GPT-4.1, Gemini, and Groq. All are
# gated behind their own API key env var, so the server still starts fine
# with only some configured — a model is only actually required at request
# time, when /patch is called with it selected.
DEFAULT_PATCH_MODEL = "gpt-4.1"

# Single source of truth for which Gemini model is used — change ONLY this
# line to switch models (e.g. once billing is set up on the Gemini side).
#   "gemini-3.1-pro-preview" -> stronger reasoning, matches the project's
#       original "Gemini 2.5 Pro" design intent, but PAID ONLY as of April
#       2026 (Google removed all Pro-tier models from the free tier).
#   "gemini-3-flash-preview" -> free tier, near-Pro reasoning quality,
#       good enough for testing without billing set up.
GEMINI_MODEL = "gemini-3-flash-preview"

# Groq: genuinely free tier, no card required at all (unlike Gemini's Pro
# models or OpenAI). Runs open-weight models fast. Used as a third fallback
# so the demo doesn't depend on any single provider's quota/billing state.
GROQ_MODEL = "openai/gpt-oss-120b"

SUPPORTED_PATCH_MODELS = {"gpt-4.1", GEMINI_MODEL, GROQ_MODEL}

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
_openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
_gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

# Groq exposes an OpenAI-compatible API, so the same OpenAI SDK works —
# just pointed at Groq's base_url instead. No new dependency needed.
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
_groq_client = (
    OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
    if GROQ_API_KEY else None
)


app = FastAPI(title="SecuTransformer Detection Server (Dual Detector)")

# ---- Load the transformer model once at startup ----
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Loading transformer model from {MODEL_DIR} on {device}...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR).to(device)
model.eval()
print("Transformer model loaded.")

# Batched + cached chunk scorer (see fast_analysis.py) and a small pool so Bandit
# can run at the same time as the transformer.
scorer = ChunkScorer(tokenizer, model, device, MAX_LENGTH)
_detector_pool = ThreadPoolExecutor(max_workers=2)   # Bandit during /analyze
_semgrep_pool = ThreadPoolExecutor(max_workers=2)    # Semgrep during /patch (separate so a slow
                                                      # Semgrep can never block live /analyze calls)
CHUNK_TOKEN_BUDGET = 480  # leaves room for the 2 special tokens inside MAX_LENGTH = 512


class CodeSnippet(BaseModel):
    code: str
    filename: str = "snippet.py"


class Finding(BaseModel):
    line: int
    issue_text: str
    severity: str
    confidence: str
    test_id: str
    test_name: str
    tip: str = ""          # one line: how to avoid this next time (filled from vuln_lessons)

    @model_validator(mode="after")
    def _fill_tip(self):
        if not self.tip:
            self.tip = lesson_tip(self.test_id, self.test_name)
        return self


class TransformerResult(BaseModel):
    prediction: str       # "vulnerable" or "safe"
    confidence: float     # probability of the predicted class
    threshold_used: float


class AnalysisResponse(BaseModel):
    bandit_findings: list[Finding]
    transformer: TransformerResult
    detectors_disagree: bool  # True if Bandit found issues but transformer says safe, or vice versa
    # Tie-break rule when the two detectors disagree: favor caution. If
    # EITHER detector flags the code as vulnerable, the final verdict is
    # "vulnerable" — a missed real vulnerability is worse than one extra
    # warning the user has to dismiss.
    final_verdict: str  # "vulnerable" or "safe"
    chunks_analyzed: int = 1   # how many function-sized chunks the transformer scored
    cache_hits: int = 0        # chunks whose score was reused (unchanged since last request)
    elapsed_ms: int = 0        # server-side time for the whole /analyze call


class PatchRequest(BaseModel):
    code: str
    finding: Finding | None = None          # single-finding mode (existing, unchanged behavior)
    findings: list[Finding] | None = None   # multi-finding mode — provide this OR `finding`, not both
    filename: str = "snippet.py"
    model: str = DEFAULT_PATCH_MODEL        # "gpt-4.1" (default), or the value of GEMINI_MODEL / GROQ_MODEL


class PatchResponse(BaseModel):
    original_code: str
    patched_code: str
    model_used: str                # the model that ACTUALLY produced the patch (may differ from requested, see fallback_used)
    fallback_used: bool             # True if the requested model failed and the other model was used instead
    fallback_reason: str | None    # explanation, only set when fallback_used is True
    validation_passed: bool        # True only if BOTH Bandit and Semgrep no longer flag the same issue/line
    remaining_bandit_findings: list[Finding]   # whatever Bandit still flags after the patch
    remaining_semgrep_findings: list[Finding]  # whatever Semgrep still flags after the patch
    syntax_ok: bool = True         # patched code parses as valid Python
    api_preserved: bool = True     # no function/class removed or signature changed
    semgrep_ran: bool = True       # False if Semgrep was offline/timed out (Bandit-only validation)
    lines_changed: int = 0         # size of the edit
    warnings: list[str] = []       # human-readable problems / risks found by the checks
    attempts: int = 1              # LLM attempts used (1 = first patch was enough, up to 1 + MAX_REPAIR_ROUNDS)
    first_attempt_passed: bool = False  # did the FIRST patch already pass validation (for the repair benchmark)
    lessons: list[dict] = []       # short 'why it is dangerous / how to avoid it' notes for the fixed rules


def _lessons_for(findings) -> list[dict]:
    seen, out = set(), []
    for f in findings:
        if f.test_id not in seen:
            seen.add(f.test_id)
            out.append(lesson_dict(f.test_id, f.test_name))
    return out


@app.get("/lesson/{rule_id}")
def get_lesson(rule_id: str):
    """Explanation for one rule id (used by the extension's 'Why is this risky?' button)."""
    d = lesson_dict(rule_id.upper())
    d["markdown"] = lesson_markdown(rule_id.upper())
    return d


@app.get("/health")
def health():
    return {"status": "ok", "transformer_loaded": True, "device": str(device)}


def _run_bandit_uncached(code: str) -> list[Finding]:
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            ["bandit", "-f", "json", tmp_path],
            capture_output=True,
            text=True,
            timeout=30,  # large files need longer than 10s
        )
        if not result.stdout:
            return []
        output = json.loads(result.stdout)
        return [
            Finding(
                line=r["line_number"],
                issue_text=r["issue_text"],
                severity=r["issue_severity"],
                confidence=r["issue_confidence"],
                test_id=r["test_id"],
                test_name=r["test_name"],
            )
            for r in output.get("results", [])
        ]
    finally:
        os.unlink(tmp_path)


_bandit_cache: "OrderedDict[str, list[Finding]]" = OrderedDict()
_bandit_cache_lock = threading.Lock()


def run_bandit(code: str) -> list[Finding]:
    """Bandit with a small LRU cache: identical code (e.g. repeated saves, or /patch
    re-validation) is not re-scanned."""
    key = hashlib.sha1(code.encode("utf-8")).hexdigest()
    with _bandit_cache_lock:
        if key in _bandit_cache:
            _bandit_cache.move_to_end(key)
            return list(_bandit_cache[key])
    result = _run_bandit_uncached(code)
    with _bandit_cache_lock:
        _bandit_cache[key] = result
        while len(_bandit_cache) > 64:
            _bandit_cache.popitem(last=False)
    return list(result)


def run_semgrep(code: str) -> list[Finding]:
    """Second validation layer, mirroring run_bandit's structure exactly.
    Uses Semgrep's default 'auto' ruleset. Results are mapped into the
    existing Finding model (same shape as Bandit's) so /analyze and /patch
    responses stay consistent — check_id -> test_id, message -> issue_text.
    """
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            ["semgrep", "--config", "auto", "--json", "--quiet", tmp_path],
            capture_output=True,
            text=True,
            timeout=60,  # semgrep's first run per-process can be slow (rule fetch/cache)
        )
        if not result.stdout:
            # with --json Semgrep always prints JSON on success, so empty output = it failed
            raise RuntimeError((result.stderr or 'semgrep produced no output').strip()[:200])
        output = json.loads(result.stdout)
        findings = []
        for r in output.get("results", []):
            extra = r.get("extra", {})
            findings.append(
                Finding(
                    line=r.get("start", {}).get("line", 0),
                    issue_text=extra.get("message", "Semgrep finding"),
                    severity=extra.get("severity", "MEDIUM"),
                    confidence=extra.get("metadata", {}).get("confidence", "MEDIUM"),
                    test_id=r.get("check_id", "unknown"),
                    test_name=r.get("check_id", "unknown"),
                )
            )
        return findings
    finally:
        os.unlink(tmp_path)


def run_transformer(code: str):
    """Chunk the file by function, score all chunks in batches (cached per chunk),
    and take the MAX probability: one vulnerable function makes the file vulnerable.
    Returns (TransformerResult, chunks_analyzed, cache_hits)."""
    chunks = chunk_code(code, scorer.count_tokens, budget=CHUNK_TOKEN_BUDGET)
    if chunks:
        probs, hits = scorer.score([c.text for c in chunks])
        vulnerable_prob = max(probs)
    else:  # empty / whitespace-only input
        vulnerable_prob, hits = 0.0, 0

    if vulnerable_prob >= THRESHOLD:
        prediction = "vulnerable"
        confidence = vulnerable_prob
    else:
        prediction = "safe"
        confidence = 1.0 - vulnerable_prob

    result = TransformerResult(
        prediction=prediction,
        confidence=round(confidence, 4),
        threshold_used=THRESHOLD,
    )
    return result, len(chunks), hits


def _syntax_problem(code: str):
    """(line, message) if the code does not parse as Python, else None. Empty input is not an error."""
    if not code.strip():
        return None
    try:
        ast.parse(code)
    except SyntaxError as e:
        return (e.lineno or 1), (e.msg or "invalid syntax")
    except (ValueError, RecursionError, MemoryError):
        return None   # e.g. null bytes: let the normal path deal with it
    return None


@app.post("/analyze", response_model=AnalysisResponse)
def analyze(snippet: CodeSnippet):
    t0 = time.perf_counter()
    # A file that does not even parse cannot be scanned: Bandit skips it and the model would only be guessing.
    # Say so clearly (and offer the normal "Fix" flow, which checks the result with the parser) instead of
    # returning a confident "vulnerable"/"safe" for broken code.
    problem = _syntax_problem(snippet.code)
    if problem:
        line, msg = problem
        return AnalysisResponse(
            bandit_findings=[Finding(line=line, issue_text=f"Syntax error: {msg}. The file cannot be scanned until it parses.",
                                     severity="MEDIUM", confidence="HIGH", test_id="SYNTAX", test_name="syntax_error")],
            transformer=TransformerResult(prediction="safe", confidence=0.0, threshold_used=THRESHOLD),
            detectors_disagree=False,
            final_verdict="syntax_error",
            chunks_analyzed=0,
            cache_hits=0,
            elapsed_ms=int((time.perf_counter() - t0) * 1000),
        )
    # Bandit runs in a worker thread (it is an external process) while the
    # transformer scores chunks on the GPU in this thread.
    bandit_future = _detector_pool.submit(run_bandit, snippet.code)
    transformer_result, n_chunks, cache_hits = run_transformer(snippet.code)
    bandit_findings = bandit_future.result()

    # "module X is imported" notices (B401-B415) are not vulnerabilities, so they do not count (same rule as the workspace scan)
    bandit_says_vulnerable = any(
        not _NON_FIXABLE.match(f.test_id) and (_COUNT_ADVISORIES or not _ADVISORY_ONLY.match(f.test_id))
        for f in bandit_findings)
    transformer_says_vulnerable = transformer_result.prediction == "vulnerable"
    disagree = bandit_says_vulnerable != transformer_says_vulnerable

    # Tie-break rule (see AnalysisResponse.final_verdict docstring above):
    # "vulnerable" wins if EITHER detector says vulnerable.
    final_verdict = "vulnerable" if (bandit_says_vulnerable or transformer_says_vulnerable) else "safe"

    return AnalysisResponse(
        bandit_findings=bandit_findings,
        transformer=transformer_result,
        detectors_disagree=disagree,
        final_verdict=final_verdict,
        chunks_analyzed=n_chunks,
        cache_hits=cache_hits,
        elapsed_ms=int((time.perf_counter() - t0) * 1000),
    )


class ScanFile(BaseModel):
    path: str
    code: str


class ScanRequest(BaseModel):
    files: list[ScanFile]
    workers: int = 4        # how many files are analysed at the same time (1 = no threading)
    fresh: bool = False     # True = empty the transformer cache first (only used for speed tests)


_NON_FIXABLE = re.compile(r"^B4(0[1-9]|1[0-5])$")  # "module X is imported" notices, nothing to patch
# Low "advisory" rules that fire on every subprocess call, even the safe list form: still shown as hints,
# but they alone do not make a file "vulnerable" (6 of the 7 false alarms in the 60-file benchmark).
# Set CODEPATCHER_COUNT_ADVISORIES=1 to bring the old behaviour back.
_ADVISORY_ONLY = re.compile(r"^B60[37]$")
_COUNT_ADVISORIES = os.environ.get("CODEPATCHER_COUNT_ADVISORIES", "0") == "1"


def isfixable_finding(finding) -> bool:
    return not _NON_FIXABLE.match(finding.test_id)


@app.post("/scan")
def scan(req: ScanRequest):
    """Scan several files in one request (used by the 'CodePatcher: Scan Workspace' command).
    Files are analysed 4 at a time: Bandit processes run in parallel, the GPU is shared safely."""
    if req.fresh:
        with scorer._cache_lock:
            scorer._cache.clear()
        with _bandit_cache_lock:
            _bandit_cache.clear()
    rows, elapsed_ms = scan_files(
        req.files,
        lambda code, path: analyze(CodeSnippet(code=code, filename=path)),
        lambda finding: not _NON_FIXABLE.match(finding.test_id),
        workers=max(1, min(req.workers, 8)),
    )
    return {"results": rows, "elapsed_ms": elapsed_ms}


# ---------------------------------------------------------------------------
# Patch generation / repair pipeline.
#
# Scope (intentionally limited for this milestone):
#   - Supports both single-finding (`finding`) and multi-finding (`findings`)
#     requests. Single-finding mode is unchanged from the original slice —
#     kept as its own code path so the already-verified behavior doesn't
#     change. Multi-finding sends all findings in one prompt/one LLM call
#     (not an iterative per-finding loop — that's a possible future upgrade
#     if one-shot multi-finding patches prove unreliable in practice).
#   - Supports GPT-4.1 (default), Gemini, and Groq — selectable per-request
#     via `model`. If the requested model is unavailable, automatically
#     retries with the next model in _MODEL_PRIORITY, then the next, until
#     one succeeds or all three are exhausted (see fallback_used/reason in
#     the response).
#   - Validation uses BOTH Bandit and Semgrep (second validation layer).
#     Still does not check the patch preserves program behavior — that gap
#     is a known open item, not solved here.
# ---------------------------------------------------------------------------

PATCH_PROMPT_TEMPLATE = """You are a secure-coding assistant. You will be given a Python file \
and a single security finding from Bandit. Rewrite the file to fix ONLY that \
finding, changing as little else as possible. Rules: keep every function/class name and signature unchanged; do not change configuration values such as host addresses, ports or URLs - if a secure fix needs a different value, read it from an environment variable and keep the old value as the default; add any import your fix needs at the top of the file; do not delete or rewrite unrelated code. Do not add explanations, \
comments about the fix, or markdown formatting — return ONLY the complete \
corrected Python source code.

Bandit finding:
- test_id: {test_id}
- test_name: {test_name}
- line: {line}
- issue: {issue_text}
- severity: {severity}
- confidence: {confidence}

Original file ({filename}):
```python
{code}
```

Return the complete corrected file content, and nothing else."""


PATCH_PROMPT_TEMPLATE_MULTI = """You are a secure-coding assistant. You will be given a Python file \
and a list of security findings from Bandit. Rewrite the file to fix ALL of \
these findings, changing as little else as possible. Rules: keep every function/class name and signature unchanged; do not change configuration values such as host addresses, ports or URLs - if a secure fix needs a different value, read it from an environment variable and keep the old value as the default; add any import your fix needs at the top of the file; do not delete or rewrite unrelated code. Do not add explanations, \
comments about the fixes, or markdown formatting — return ONLY the complete \
corrected Python source code.

Bandit findings:
{findings_block}

Original file ({filename}):
```python
{code}
```

Return the complete corrected file content, and nothing else."""


def _format_findings_block(findings: list[Finding]) -> str:
    blocks = []
    for i, f in enumerate(findings, start=1):
        blocks.append(
            f"{i}. test_id: {f.test_id}\n"
            f"   test_name: {f.test_name}\n"
            f"   line: {f.line}\n"
            f"   issue: {f.issue_text}\n"
            f"   severity: {f.severity}\n"
            f"   confidence: {f.confidence}"
        )
    return "\n".join(blocks)


def _strip_code_fence(text: str) -> str:
    # Models sometimes wrap output in a code fence despite instructions not to.
    # Strip it defensively rather than trusting the prompt alone.
    if text.startswith("```"):
        lines = text.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines)
    return text


class ModelUnavailableError(Exception):
    """Raised when a model can't be used right now (missing key, rate limit,
    auth failure, API error, etc). Kept separate from a bad/unknown model
    name (that's a client input error -> HTTPException(400), never a reason
    to fall back to the other model)."""

    def __init__(self, model: str, reason: str):
        self.model = model
        self.reason = reason
        super().__init__(f"{model} unavailable: {reason}")


def _call_llm(prompt: str, model: str) -> str:
    """Single dispatch point for both models. Raises ModelUnavailableError
    for anything that should trigger a fallback to the other model (missing
    key, rate limit / no credits, auth failure, any other API error), and
    HTTPException(400) only for a genuinely unrecognized model name."""
    if model not in SUPPORTED_PATCH_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported model '{model}'. Supported: {sorted(SUPPORTED_PATCH_MODELS)}.",
        )

    if model == "gpt-4.1":
        if _openai_client is None:
            raise ModelUnavailableError(model, "OPENAI_API_KEY is not set on the server.")
        try:
            response = _openai_client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
            )
        except Exception as exc:  # openai.RateLimitError, AuthenticationError, APIError, etc.
            raise ModelUnavailableError(model, str(exc)) from exc
        return response.choices[0].message.content.strip()

    if model == GEMINI_MODEL:
        if _gemini_client is None:
            raise ModelUnavailableError(model, "GEMINI_API_KEY is not set on the server.")
        try:
            response = _gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
            )
        except Exception as exc:
            raise ModelUnavailableError(model, str(exc)) from exc
        return response.text.strip()

    if model == GROQ_MODEL:
        if _groq_client is None:
            raise ModelUnavailableError(model, "GROQ_API_KEY is not set on the server.")
        try:
            response = _groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
            )
        except Exception as exc:
            raise ModelUnavailableError(model, str(exc)) from exc
        return response.choices[0].message.content.strip()

    # Unreachable given the SUPPORTED_PATCH_MODELS check above, but keeps
    # the function honest if a model is added to the set without a branch.
    raise HTTPException(status_code=500, detail=f"No implementation wired for model '{model}'.")


# Priority order to try models in. The requested model always goes first;
# these are the models tried afterward, in this fixed order, until one
# succeeds or all are exhausted. Groq is listed last since it's the newest
# addition (added specifically as a genuinely-free, no-card-required option
# for when both GPT-4.1 and Gemini are unavailable at the same time).
_MODEL_PRIORITY = ["gpt-4.1", GROQ_MODEL]


_semgrep_cache: "OrderedDict[str, list[Finding]]" = OrderedDict()
_semgrep_cache_lock = threading.Lock()


def run_semgrep_safe(code: str):
    """Returns (findings, error_message_or_None). Never raises: Semgrep needs network
    access for its rules the first time, so it must not be able to crash /patch."""
    key = hashlib.sha1(code.encode("utf-8")).hexdigest()
    with _semgrep_cache_lock:
        if key in _semgrep_cache:
            _semgrep_cache.move_to_end(key)
            return list(_semgrep_cache[key]), None
    try:
        result = run_semgrep(code)
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError, RuntimeError, json.JSONDecodeError) as exc:
        return [], f"{type(exc).__name__}: {exc}"
    with _semgrep_cache_lock:
        _semgrep_cache[key] = result
        while len(_semgrep_cache) > 32:
            _semgrep_cache.popitem(last=False)
    return list(result), None


def _call_llm_with_fallback(prompt: str, requested_model: str) -> tuple[str, str, bool, str | None]:
    """Tries the requested model first. If it's unavailable (missing key,
    rate limit / no credits, provider outage, etc), automatically retries
    with the next model in _MODEL_PRIORITY, and the next, until one
    succeeds or all three are exhausted.
    Returns (patched_text, model_actually_used, fallback_used, fallback_reason).
    If ALL models fail, raises HTTPException(503) listing every error."""
    order = [requested_model] + [m for m in _MODEL_PRIORITY if m != requested_model]
    errors = []

    for i, model in enumerate(order):
        try:
            text = _call_llm(prompt, model)
            if i == 0:
                return text, model, False, None
            fallback_reason = (
                f"Requested model '{requested_model}' was unavailable "
                f"({errors[0][1]}); used '{model}' instead."
                if len(errors) == 1 else
                f"Requested model '{requested_model}' and other model(s) were unavailable "
                f"({'; '.join(f'{m}: {r}' for m, r in errors)}); used '{model}' instead."
            )
            return text, model, True, fallback_reason
        except ModelUnavailableError as exc:
            errors.append((model, exc.reason))
            continue

    raise HTTPException(
        status_code=503,
        detail="All models unavailable. " + " | ".join(f"{m}: {r}" for m, r in errors),
    )


def generate_patch(
    code: str, finding: Finding, filename: str, model: str = DEFAULT_PATCH_MODEL
) -> tuple[str, str, bool, str | None]:
    prompt = PATCH_PROMPT_TEMPLATE.format(
        test_id=finding.test_id,
        test_name=finding.test_name,
        line=finding.line,
        issue_text=finding.issue_text,
        severity=finding.severity,
        confidence=finding.confidence,
        filename=filename,
        code=code,
    )
    return _call_llm_with_fallback(prompt, model)


def generate_patch_multi(
    code: str, findings: list[Finding], filename: str, model: str = DEFAULT_PATCH_MODEL
) -> tuple[str, str, bool, str | None]:
    """Multi-finding variant: same call/response handling as generate_patch,
    but sends all findings in one prompt so the model fixes them together
    instead of one isolated call per finding."""
    prompt = PATCH_PROMPT_TEMPLATE_MULTI.format(
        findings_block=_format_findings_block(findings),
        filename=filename,
        code=code,
    )
    return _call_llm_with_fallback(prompt, model)


MAX_REPAIR_ROUNDS = 2  # extra attempts after the first one, only when validation fails


def _patch_once(code, findings, filename, model):
    """One LLM patch attempt on `code` for `findings`. Returns (patched_code, model_used, fallback_used, reason, notes)."""
    if len(code.splitlines()) > REGION_PATCH_MIN_LINES:
        return patch_by_regions(code, findings, lambda p: _call_llm_with_fallback(p, model))
    if len(findings) == 1:
        text, m, fb, why = generate_patch(code, findings[0], filename, model)
    else:
        text, m, fb, why = generate_patch_multi(code, findings, filename, model)
    return text, m, fb, why, []


def _validate_attempt(original, patched, targets):
    """Run Bandit + Semgrep on the patched code and all the safety checks."""
    sg_orig_f = _semgrep_pool.submit(run_semgrep_safe, original)
    sg_new_f = _semgrep_pool.submit(run_semgrep_safe, patched)
    bandit_orig = run_bandit(original)          # usually a cache hit: /analyze just scanned it
    remaining_bandit = run_bandit(patched)
    semgrep_orig, sg_orig_err = sg_orig_f.result()
    remaining_semgrep, sg_new_err = sg_new_f.result()
    checks = validate_patch(
        original=original, patched=patched, targets=targets,
        bandit_orig=bandit_orig, bandit_new=remaining_bandit,
        semgrep_orig=semgrep_orig, semgrep_new=remaining_semgrep,
        semgrep_error=sg_orig_err or sg_new_err,
    )
    return checks, remaining_bandit, remaining_semgrep, semgrep_orig


@app.post("/patch", response_model=PatchResponse)
def patch(req: PatchRequest):
    if req.findings:
        target_findings = req.findings
    elif req.finding:
        target_findings = [req.finding]
    else:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'finding' (single) or 'findings' (multiple) in the request.",
        )

    # ---- attempt 1: patch the original code ----
    patched, model_used, fallback_used, fallback_reason, notes = _patch_once(
        req.code, target_findings, req.filename, req.model
    )
    patched = extract_code(patched, req.code)   # strip fences / prose / duplicated file
    checks, rem_bandit, rem_semgrep, sg_orig_findings = _validate_attempt(req.code, patched, target_findings)
    attempts = [(patched, checks, rem_bandit, rem_semgrep, list(notes))]
    first_attempt_passed = checks["validation_passed"]

    # ---- self-repair: if findings of the targeted rules are still there, give the patched code
    # back to the model with ONLY the still-open findings (line numbers are from the patched code).
    # Stops as soon as validation passes, the code stops parsing, or nothing targeted is left.
    target_rules = {t.test_id for t in target_findings}
    for _ in range(MAX_REPAIR_ROUNDS):
        last_patched, last_checks, last_bandit, last_semgrep, _n = attempts[-1]
        if last_checks["validation_passed"] or not last_checks["syntax_ok"]:
            break
        still_open = [f for f in last_bandit if f.test_id in target_rules and isfixable_finding(f)]
        # Semgrep rules that fired on the targeted lines before the patch and still fire now
        if last_checks["semgrep_ran"]:
            open_sg_rules = set(unresolved_by_rule(sg_orig_findings, last_semgrep, target_findings,
                                                   tolerance_lines=1, only_target_lines=True))
            still_open += [f for f in last_semgrep if f.test_id in open_sg_rules]
        if not still_open:
            break
        try:
            p2, m2, fb2, why2, n2 = _patch_once(last_patched, still_open, req.filename, req.model)
        except HTTPException:
            break  # all models busy: keep what we have
        p2 = extract_code(p2, req.code)
        c2, b2, s2, _ = _validate_attempt(req.code, p2, target_findings)
        attempts.append((p2, c2, b2, s2, list(n2)))
        model_used = m2
        fallback_used = fallback_used or fb2
        fallback_reason = fallback_reason or why2

    # ---- pick the best attempt: a passing one, otherwise the one with fewest open findings ----
    def rank(a):
        _p, c, b, _s, _n = a
        return (0 if c["validation_passed"] else 1, 0 if c["syntax_ok"] else 1, len(b))
    best = min(attempts, key=rank)
    patched, checks, rem_bandit, rem_semgrep, notes = best

    warnings = list(notes) + list(checks["warnings"])
    if len(attempts) > 1:
        if checks["validation_passed"]:
            warnings.insert(0, f"Needed {len(attempts)} attempts: the first patch left findings open, the repair round fixed them.")
        else:
            warnings.insert(0, f"Tried {len(attempts)} times; the best attempt is shown.")

    return PatchResponse(
        original_code=req.code,
        patched_code=patched,
        model_used=model_used,
        fallback_used=fallback_used,
        fallback_reason=fallback_reason,
        validation_passed=checks["validation_passed"],
        remaining_bandit_findings=rem_bandit,
        remaining_semgrep_findings=rem_semgrep,
        syntax_ok=checks["syntax_ok"],
        api_preserved=checks["api_preserved"],
        semgrep_ran=checks["semgrep_ran"],
        lines_changed=checks["lines_changed"],
        warnings=warnings,
        attempts=len(attempts),
        first_attempt_passed=first_attempt_passed,
        lessons=_lessons_for(target_findings),
    )
