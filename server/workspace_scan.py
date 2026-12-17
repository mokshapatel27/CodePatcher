"""
workspace_scan.py - scan many files at once (used by POST /scan and the "Scan Workspace" command).

Pure Python on purpose: the real analyzer is passed in, so this can be unit-tested without a GPU.
"""
import time
from concurrent.futures import ThreadPoolExecutor

SEV_KEY = {"HIGH": "high", "MEDIUM": "medium", "LOW": "low"}
MAX_ISSUES_PER_FILE = 40


def _ml_probability(transformer):
    """AnalysisResponse stores the confidence of the PREDICTED class; turn it into P(vulnerable)."""
    c = float(transformer.confidence)
    return c if transformer.prediction == "vulnerable" else 1.0 - c


def scan_files(files, analyze_fn, is_fixable, workers=4):
    """files: objects with .path and .code.   analyze_fn(code, path) -> AnalysisResponse-like.
    Returns (list of per-file dicts, elapsed_ms)."""
    t0 = time.perf_counter()

    def one(f):
        row = {"path": f.path, "lines": len(f.code.splitlines()), "verdict": "safe", "ml_probability": 0.0,
               "high": 0, "medium": 0, "low": 0, "issues": [], "chunks": 0, "elapsed_ms": 0, "error": None}
        t1 = time.perf_counter()
        try:
            r = analyze_fn(f.code, f.path)
            fixable = [x for x in r.bandit_findings if is_fixable(x)]
            for x in fixable:
                key = SEV_KEY.get(str(x.severity).upper())
                if key:
                    row[key] += 1
            row["issues"] = [
                {"line": x.line, "test_id": x.test_id, "severity": x.severity, "issue_text": x.issue_text}
                for x in sorted(fixable, key=lambda y: y.line)[:MAX_ISSUES_PER_FILE]
            ]
            row["ml_probability"] = round(_ml_probability(r.transformer), 4)
            row["chunks"] = getattr(r, "chunks_analyzed", 0)
            # same rule as /analyze: vulnerable if EITHER detector flags it
            row["verdict"] = "vulnerable" if (fixable or r.transformer.prediction == "vulnerable") else "safe"
        except Exception as exc:  # one bad file must never break the whole scan
            row["error"] = f"{type(exc).__name__}: {str(exc)[:200]}"
        row["elapsed_ms"] = int((time.perf_counter() - t1) * 1000)
        return row

    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(one, files))
    return rows, int((time.perf_counter() - t0) * 1000)
