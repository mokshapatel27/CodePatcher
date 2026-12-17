"""
patch_checks.py - deterministic safety checks for LLM-generated patches.

Pure Python (no FastAPI / torch), so it can be unit-tested on its own.

What it checks, and why each one exists (all came from real failures in the benchmark):

  1. extract_code()      - LLMs wrap code in ``` fences, add prose, or even duplicate the file
                           with a stray ```python marker (benchmark case 05).
  2. check_syntax()      - a patch that does not parse must NEVER pass validation.
  3. new_undefined_names - catches "uses ast.literal_eval but forgot `import ast`".
                           (optional: needs `pip install pyflakes`)
  4. api_changes()       - a fix must not delete/rename functions or change their signatures.
  5. literal_warnings()  - catches silent value changes such as 0.0.0.0 -> 127.0.0.1
                           (benchmark case 08): technically "secure", but changes behaviour.
  6. unresolved_*()      - did the targeted findings really go away? Counts findings per rule
                           before/after instead of comparing line numbers (a patch shifts lines).
"""

import ast
import difflib
import re
from collections import Counter

# --------------------------------------------------------------------------- 1. extraction

_FENCE_LINE = re.compile(r"^[ \t]*```.*$", re.M)


def extract_code(text: str, original: str = "") -> str:
    """Pull the Python source out of an LLM reply.

    Splits on fence lines and keeps the longest segment that parses as Python
    (falls back to the longest segment). This handles: plain code, ```python fenced
    code, prose before/after the fence, and a duplicated file with a stray fence.
    """
    text = text.replace("\r\n", "\n").strip("\n")
    segments = [s.strip("\n") for s in _FENCE_LINE.split(text) if s.strip()]
    if not segments:
        return ""

    def parses(s: str) -> bool:
        try:
            ast.parse(s)
            return True
        except (SyntaxError, ValueError, RecursionError):
            return False

    parseable = [s for s in segments if parses(s)]
    code = max(parseable or segments, key=len)

    # keep the original file's trailing-newline convention so the diff has no noise
    code = code.rstrip("\n")
    if original.endswith("\n") or not original:
        code += "\n"
    return code


# --------------------------------------------------------------------------- 2. syntax

def check_syntax(code: str):
    """Return (ok, error_message_or_None)."""
    try:
        ast.parse(code)
        return True, None
    except SyntaxError as e:
        return False, f"SyntaxError on line {e.lineno}: {e.msg}"
    except (ValueError, RecursionError) as e:
        return False, f"{type(e).__name__}: {e}"


# --------------------------------------------------------------------------- 3. undefined names

def _undefined_names(code: str):
    try:
        from pyflakes.checker import Checker
        from pyflakes.messages import UndefinedName
    except ImportError:
        return None  # pyflakes not installed -> check skipped
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return None
    return {m.message_args[0] for m in Checker(tree).messages if isinstance(m, UndefinedName)}


def new_undefined_names(original: str, patched: str):
    """Names that are undefined in the patch but were not undefined in the original."""
    before, after = _undefined_names(original), _undefined_names(patched)
    if before is None or after is None:
        return None
    return sorted(after - before)


# --------------------------------------------------------------------------- 4. API preserved

def _sig(fn) -> tuple:
    a = fn.args
    return (
        tuple(x.arg for x in a.posonlyargs + a.args),
        a.vararg.arg if a.vararg else None,
        tuple(x.arg for x in a.kwonlyargs),
        a.kwarg.arg if a.kwarg else None,
        len(a.defaults),
    )


def _collect_api(tree, prefix=""):
    api = {}
    for node in getattr(tree, "body", []):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            api[prefix + node.name] = ("function", _sig(node))
        elif isinstance(node, ast.ClassDef):
            api[prefix + node.name] = ("class", None)
            api.update(_collect_api(node, prefix + node.name + "."))
    return api


def api_changes(original: str, patched: str):
    """List of problems: functions/classes removed or with changed signatures."""
    try:
        before = _collect_api(ast.parse(original))
        after = _collect_api(ast.parse(patched))
    except (SyntaxError, ValueError):
        return []
    problems = []
    for name, (kind, sig) in before.items():
        if name not in after:
            problems.append(f"{kind} '{name}' was removed or renamed")
        elif kind == "function" and after[name][1] != sig:
            problems.append(f"signature of '{name}' changed")
    return problems


# --------------------------------------------------------------------------- 5. literal changes

_HOSTLIKE = re.compile(r"^(\d{1,3}(\.\d{1,3}){3}|localhost|https?://\S+)$", re.I)


def _host_literals(code: str):
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return set()
    return {
        n.value
        for n in ast.walk(tree)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and _HOSTLIKE.match(n.value.strip())
    }


def literal_warnings(original: str, patched: str):
    removed = _host_literals(original) - _host_literals(patched)
    return [
        f"address/URL '{v}' no longer appears in the patched code - runtime behaviour may have changed"
        for v in sorted(removed)
    ]


# --------------------------------------------------------------------------- diff size

def lines_changed(original: str, patched: str) -> int:
    a, b = original.splitlines(), patched.splitlines()
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return sum(max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal")


# --------------------------------------------------------------------------- behaviour-change risks
# A patch can pass every automated check and still change what the program does.
# These are the common "secure fix = different behaviour" cases. They are warnings only:
# they never fail validation, they tell the reviewer what to look at in the diff.

def _call_name(node) -> str:
    f = node.func
    parts = []
    while isinstance(f, ast.Attribute):
        parts.append(f.attr)
        f = f.value
    if isinstance(f, ast.Name):
        parts.append(f.id)
    return ".".join(reversed(parts))


def _facts(code: str):
    """Collect counts of the constructs we care about (None if the code does not parse)."""
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return None
    f = {"calls": Counter(), "asserts": 0, "raises": 0, "shell_true": 0, "verify_false": 0,
         "env_keys": set(), "imports": set(), "debug_true": 0,
         "env_defaults": set(), "strs": set()}
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            name = _call_name(n)
            f["calls"][name] += 1
            f["calls"][name.split(".")[-1]] += 1
            for kw in n.keywords:
                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    f["shell_true"] += 1
                if kw.arg == "verify" and isinstance(kw.value, ast.Constant) and kw.value.value is False:
                    f["verify_false"] += 1
                if kw.arg == "debug" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    f["debug_true"] += 1
            if name in ("os.getenv", "os.environ.get") and n.args and isinstance(n.args[0], ast.Constant):
                has_default = len(n.args) > 1 or any(k.arg == "default" for k in n.keywords)
                if has_default:   # a default value means the code still runs when the variable is not set
                    d = n.args[1] if len(n.args) > 1 else [k.value for k in n.keywords if k.arg == "default"][0]
                    if isinstance(d, ast.Constant) and isinstance(d.value, str):
                        f["env_defaults"].add(d.value)
                else:
                    f["env_keys"].add(str(n.args[0].value))
        elif isinstance(n, ast.Subscript):
            v = n.value
            if (isinstance(v, ast.Attribute) and v.attr == "environ" and isinstance(n.slice, ast.Constant)):
                f["env_keys"].add(str(n.slice.value))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            f["strs"].add(n.value)
        elif isinstance(n, ast.Assert):
            f["asserts"] += 1
        elif isinstance(n, ast.Raise):
            f["raises"] += 1
        elif isinstance(n, ast.Import):
            f["imports"].update(a.name.split(".")[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            f["imports"].add(n.module.split(".")[0])
    return f


def _gone(a, b, name):      # call present before, absent (fewer) now
    return a["calls"][name] > b["calls"][name]


def _new(a, b, name):       # call added by the patch
    return b["calls"][name] > a["calls"][name]


def behaviour_risks(original: str, patched: str):
    """Return a list of short, specific warnings about likely behaviour changes."""
    a, b = _facts(original), _facts(patched)
    if a is None or b is None:
        return []
    out = []

    unsafe_load = [n for n in ("pickle.load", "pickle.loads", "marshal.load", "marshal.loads") if _gone(a, b, n)]
    if unsafe_load and (_new(a, b, "json.loads") or _new(a, b, "json.load")):
        out.append("data format changed from pickle/marshal to JSON - existing stored data will no longer load, "
                   "and objects JSON cannot represent (sets, custom classes) will fail")
    elif unsafe_load:
        out.append("pickle/marshal loading was replaced - check that stored data is still read correctly")

    if _gone(a, b, "yaml.load") and _new(a, b, "yaml.safe_load"):
        out.append("yaml.load replaced by safe_load - YAML files that use custom Python tags will now fail to load")

    if _gone(a, b, "eval") and (_new(a, b, "ast.literal_eval") or _new(a, b, "literal_eval")):
        out.append("eval replaced by literal_eval - only plain literals are accepted now, "
                   "expressions/function calls in the input will raise an error")
    elif _gone(a, b, "eval") or _gone(a, b, "exec"):
        out.append("eval/exec was removed or replaced - check the feature that relied on evaluating code")

    if b["asserts"] < a["asserts"] and b["raises"] > a["raises"]:
        out.append("assert replaced by raise - the exception type changes (AssertionError becomes something else), "
                   "so callers that catch AssertionError will no longer catch it")
    elif b["asserts"] < a["asserts"]:
        out.append("an assert was removed - the check it performed may no longer happen")

    if b["shell_true"] < a["shell_true"]:
        out.append("subprocess no longer uses shell=True - pipes, wildcards, '&&' and environment-variable "
                   "expansion in the command string stop working; the command must now be a list of arguments")

    if b["verify_false"] < a["verify_false"]:
        out.append("TLS verification is now ON - requests to servers with self-signed or invalid certificates will fail")

    weak = [h for h in ("hashlib.md5", "hashlib.sha1", "md5", "sha1") if _gone(a, b, h)]
    if weak and (_new(a, b, "hashlib.sha256") or _new(a, b, "sha256") or _new(a, b, "bcrypt.hashpw")
                 or _new(a, b, "pbkdf2_hmac") or _new(a, b, "scrypt")):
        out.append("hash algorithm changed - hashes already stored (passwords, checksums, cache keys) will no longer match")

    if _gone(a, b, "random.random") or _gone(a, b, "random.randint") or _gone(a, b, "random.choice"):
        if _new(a, b, "secrets.token_hex") or _new(a, b, "secrets.choice") or _new(a, b, "secrets.randbelow") \
                or _new(a, b, "secrets.token_urlsafe"):
            out.append("random replaced by secrets - values can no longer be seeded, so results are not reproducible")

    if _gone(a, b, "tempfile.mktemp") and (_new(a, b, "tempfile.mkstemp") or _new(a, b, "tempfile.NamedTemporaryFile")):
        out.append("tempfile.mktemp replaced - the new call returns an open file (or fd) instead of just a name, "
                   "so the code using it may need changes")

    if b["debug_true"] < a["debug_true"]:
        out.append("debug mode turned off - the interactive debugger and auto-reload no longer work")

    new_env = sorted(b["env_keys"] - a["env_keys"])
    if new_env:
        out.append("now reads " + ", ".join(new_env[:4]) + " from the environment - it must be set before running, "
                   "otherwise the code fails or gets None")

    kept = sorted(d for d in b["env_defaults"] if len(d) >= 6 and d in a["strs"])
    if kept:
        out.append("the original hard-coded value is still in the code as the default of os.getenv - "
                   "the secret/value is still exposed in the source, so this only looks fixed")

    if any(x.startswith("/tmp") for x in a["strs"]) and _new(a, b, "tempfile.gettempdir"):
        out.append("tempfile.gettempdir() returns /tmp on Linux - the file still goes to a predictable path in /tmp, "
                   "so the temp-file risk is not really removed")

    stdlib = getattr(__import__("sys"), "stdlib_module_names", None)
    if stdlib:
        added = sorted(m for m in (b["imports"] - a["imports"]) if m not in stdlib and m != "__future__")
        if added:
            out.append("patch imports third-party package(s) " + ", ".join(added) +
                       " - make sure they are in requirements.txt")
    return out


# --------------------------------------------------------------------------- 6. findings resolved

def unresolved_by_rule(orig_findings, new_findings, targets, tolerance_lines=0, only_target_lines=False):
    """Which targeted rule ids are NOT resolved?

    Counts findings per rule before/after instead of comparing line numbers, because a
    patch usually shifts lines (new imports etc.).

    - Bandit: targets are the findings the user asked to fix; their test_id is the key.
    - Semgrep (only_target_lines=True): the rules to watch are the ones that fired on the
      targeted lines (+/- tolerance) in the ORIGINAL code.
    A rule is resolved when  count_after <= count_before - number_targeted_of_that_rule.
    """
    target_lines = {t.line for t in targets}
    if only_target_lines:
        watch = Counter(
            f.test_id
            for f in orig_findings
            if any(abs(f.line - ln) <= tolerance_lines for ln in target_lines)
        )
    else:
        watch = Counter(t.test_id for t in targets)

    before = Counter(f.test_id for f in orig_findings)
    after = Counter(f.test_id for f in new_findings)

    unresolved = []
    for rule, n_targeted in watch.items():
        allowed = max(0, before[rule] - n_targeted)
        if after[rule] > allowed:
            unresolved.append(rule)
    return sorted(unresolved)


# --------------------------------------------------------------------------- orchestrator

def validate_patch(original, patched, targets, bandit_orig, bandit_new,
                   semgrep_orig, semgrep_new, semgrep_error=None):
    """Run every check and return a dict the /patch endpoint can put in its response."""
    warnings = []

    syntax_ok, syntax_err = check_syntax(patched)
    if not syntax_ok:
        warnings.append(f"Patched code is not valid Python ({syntax_err}).")

    undefined = new_undefined_names(original, patched) if syntax_ok else None
    names_ok = not undefined
    if undefined:
        warnings.append("Patched code uses names that are never defined/imported: " + ", ".join(undefined) + ".")

    api_problems = api_changes(original, patched) if syntax_ok else []
    for p in api_problems:
        warnings.append(f"Behaviour risk: {p}.")

    if syntax_ok:
        warnings.extend(literal_warnings(original, patched))

    risks = behaviour_risks(original, patched) if syntax_ok else []
    for r in risks:
        warnings.append("Behaviour change: " + r + ".")

    changed = lines_changed(original, patched)
    total = max(1, len(original.splitlines()))
    if changed > 12 and changed / total > 0.4:
        warnings.append(f"Large rewrite: {changed} of {total} lines changed - review the diff carefully.")

    bandit_unresolved = unresolved_by_rule(bandit_orig, bandit_new, targets) if syntax_ok else []
    if bandit_unresolved:
        warnings.append("Bandit still reports: " + ", ".join(bandit_unresolved) + ".")

    semgrep_ran = semgrep_error is None
    semgrep_unresolved = []
    if semgrep_ran and syntax_ok:
        semgrep_unresolved = unresolved_by_rule(
            semgrep_orig, semgrep_new, targets, tolerance_lines=1, only_target_lines=True
        )
        if semgrep_unresolved:
            warnings.append("Semgrep still reports: " + ", ".join(semgrep_unresolved) + ".")
    elif not semgrep_ran:
        warnings.append("Semgrep could not run (offline or timed out) - validated with Bandit only.")

    passed = (
        syntax_ok
        and names_ok
        and not api_problems
        and not bandit_unresolved
        and not semgrep_unresolved
    )
    return {
        "validation_passed": passed,
        "syntax_ok": syntax_ok,
        "api_preserved": not api_problems,
        "semgrep_ran": semgrep_ran,
        "lines_changed": changed,
        "behaviour_risks": risks,
        "warnings": warnings,
    }
