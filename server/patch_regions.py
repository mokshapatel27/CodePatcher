"""
patch_regions.py - patch LARGE files by sending the LLM only the functions that contain findings.

Why: asking an LLM to re-type a whole 500-line file hits its output-token limit; the reply is
cut off halfway (observed: ~300 lines came back, the rest of the file was lost). Here the LLM
only ever sees/returns the few top-level blocks (function / class / statement) that contain a
finding, and we splice the fixed blocks back into the untouched original file.

Pure Python (no FastAPI) so it can be unit-tested with a fake LLM.
"""
import ast
import re
import sys
from concurrent.futures import ThreadPoolExecutor

from patch_checks import new_undefined_names

MARK = "# ==== BLOCK {n} ===="
MARK_RE = re.compile(r"^[ \t]*# ==== BLOCK (\d+) ====[ \t]*$", re.M)

REGION_PROMPT = """You are a secure-coding assistant. Below are {n} separate blocks of Python code \
taken from one file, each preceded by a marker line like `# ==== BLOCK 1 ====`. Each block lists the \
Bandit findings it must fix (line numbers are relative to the block, first line = 1).

Rules: fix ALL listed findings, changing as little else as possible. Keep every function/class name and \
signature unchanged. Do not change configuration values such as host addresses, ports or URLs - if a \
secure fix needs a different value, read it from an environment variable and keep the old value as the \
default. You may use modules in your fix without importing them (imports are added automatically). \
Return the blocks in the same order, each one preceded by its SAME marker line. Do not add explanations \
or markdown formatting - return ONLY the code with the marker lines.

{blocks}
"""


def _top_level_blocks(code):
    tree = ast.parse(code)
    out = []
    for node in tree.body:
        start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
        out.append((start, node.end_lineno))
    return out


def _fmt_findings(findings, start):
    return "\n".join(
        f"  - {f.test_id} {f.test_name} (line {f.line - start + 1}): {f.issue_text}" for f in findings
    )


def _strip_fences(text):
    return "\n".join(l for l in text.replace("\r\n", "\n").split("\n") if not l.strip().startswith("```"))


def _parse_reply(text, ids):
    """-> {block_id: code} or None if the reply is not usable."""
    text = _strip_fences(text)
    parts = MARK_RE.split(text)  # [pre, id, body, id, body ...]
    got = {}
    for i in range(1, len(parts) - 1, 2):
        got[int(parts[i])] = parts[i + 1].strip("\n")
    if set(got) != set(ids):
        return None
    for body in got.values():
        try:
            ast.parse(body)
        except (SyntaxError, ValueError):
            return None
    return got


def _batches(items, max_lines=100, max_blocks=8):
    cur, size = [], 0
    for it in items:
        n = it["end"] - it["start"] + 1
        if cur and (size + n > max_lines or len(cur) >= max_blocks):
            yield cur
            cur, size = [], 0
        cur.append(it)
        size += n
    if cur:
        yield cur


def _ask(batch, call_llm, lines):
    ids = [b["id"] for b in batch]
    blocks = "\n\n".join(
        f"{MARK.format(n=b['id'])}\nFindings to fix:\n{_fmt_findings(b['findings'], b['start'])}\n"
        f"Code:\n" + "\n".join(lines[b["start"] - 1:b["end"]])
        for b in batch
    )
    text, model, fb, reason = call_llm(REGION_PROMPT.format(n=len(batch), blocks=blocks))
    return _parse_reply(text, ids), model, fb, reason


def _add_missing_imports(original, patched):
    missing = new_undefined_names(original, patched) or []
    known = set(sys.stdlib_module_names) | {"requests", "yaml"}
    to_add = [m for m in missing if m in known]
    if not to_add:
        return patched, []
    lines = patched.split("\n")
    tree = ast.parse(patched)
    imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    if imports:
        at = imports[-1].end_lineno
    elif tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant):
        at = tree.body[0].end_lineno
    else:
        at = 0
    lines[at:at] = [f"import {m}" for m in to_add]
    return "\n".join(lines), to_add


def patch_by_regions(code, findings, call_llm, workers=3):
    """Returns (patched_code, model_used, fallback_used, fallback_reason, notes)."""
    lines = code.split("\n")
    blocks = _top_level_blocks(code)
    groups = {}
    for f in findings:
        for i, (s, e) in enumerate(blocks):
            if s <= f.line <= e:
                groups.setdefault(i, []).append(f)
                break
    items = [
        {"id": k + 1, "start": blocks[i][0], "end": blocks[i][1], "findings": groups[i]}
        for k, i in enumerate(sorted(groups))
    ]
    notes, fixed, models, fb_any, fb_reason = [], {}, [], False, None

    def run(batch):
        res = _ask(batch, call_llm, lines)
        if res[0] is None and len(batch) > 1:  # unusable reply -> retry one block at a time
            out, last = {}, res
            for b in batch:
                r = _ask([b], call_llm, lines)
                last = r
                if r[0]:
                    out.update(r[0])
            return out, last[1], last[2], last[3]
        return res

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(run, list(_batches(items))))
    for got, model, fb, reason in results:
        models.append(model)
        if fb:
            fb_any, fb_reason = True, reason
        fixed.update(got or {})

    by_id = {it["id"]: it for it in items}
    for bid in sorted(by_id, reverse=True):  # bottom-up so earlier line numbers stay valid
        it = by_id[bid]
        if bid in fixed:
            lines[it["start"] - 1:it["end"]] = fixed[bid].split("\n")
        else:
            notes.append(f"Could not fix the block at lines {it['start']}-{it['end']}; left unchanged.")
    patched = "\n".join(lines)
    patched, added = _add_missing_imports(code, patched)
    if added:
        notes.append("Added missing imports: " + ", ".join(added) + ".")
    model_used = max(set(models), key=models.count) if models else ""
    return patched, model_used, fb_any, fb_reason, notes
