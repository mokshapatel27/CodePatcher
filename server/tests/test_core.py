"""
Automated tests for CodePatcher's checking code (no GPU, no API keys, no server needed).

Run from the server folder:
    python -m unittest discover -s tests -v
"""
import os, sys, types, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import patch_checks as pc
from workspace_scan import scan_files


class F:  # tiny stand-in for a Finding
    def __init__(self, test_id, line=1, severity="HIGH"):
        self.test_id, self.line, self.severity = test_id, line, severity


class ExtractCode(unittest.TestCase):
    def test_plain_code(self):
        self.assertEqual(pc.extract_code("x = 1\n", "y = 2\n"), "x = 1\n")

    def test_fenced_code_with_prose(self):
        reply = "Here is the fix:\n```python\nimport os\nx = os.getcwd()\n```\nHope it helps."
        out = pc.extract_code(reply, "x = 1\n")
        self.assertIn("import os", out)
        self.assertNotIn("Hope it helps", out)

    def test_empty_reply(self):
        self.assertEqual(pc.extract_code("", ""), "")


class Syntax(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(pc.check_syntax("x = 1"), (True, None))

    def test_missing_bracket(self):
        ok, msg = pc.check_syntax("print(1\n")
        self.assertFalse(ok)
        self.assertIn("line", msg)


class UndefinedNamesAndApi(unittest.TestCase):
    def test_forgotten_import_is_caught(self):
        before = "def f(s):\n    return eval(s)\n"
        after = "def f(s):\n    return ast.literal_eval(s)\n"
        self.assertEqual(pc.new_undefined_names(before, after), ["ast"])

    def test_import_added_is_fine(self):
        after = "import ast\n\ndef f(s):\n    return ast.literal_eval(s)\n"
        self.assertEqual(pc.new_undefined_names("def f(s):\n    return eval(s)\n", after), [])

    def test_removed_function_detected(self):
        self.assertTrue(pc.api_changes("def a(): pass\ndef b(): pass\n", "def a(): pass\n"))

    def test_signature_change_detected(self):
        self.assertTrue(pc.api_changes("def a(x): pass\n", "def a(x, y): pass\n"))

    def test_same_api_ok(self):
        self.assertEqual(pc.api_changes("def a(x): pass\n", "def a(x):\n    return 1\n"), [])


class UnresolvedRules(unittest.TestCase):
    def test_fixed(self):
        t = [F("B602", 5)]
        self.assertEqual(pc.unresolved_by_rule(t, [], t), [])

    def test_still_there(self):
        t = [F("B602", 5)]
        self.assertEqual(pc.unresolved_by_rule(t, [F("B602", 9)], t), ["B602"])

    def test_one_of_two_fixed(self):
        both = [F("B602", 5), F("B602", 20)]
        self.assertEqual(pc.unresolved_by_rule(both, [F("B602", 20)], both), ["B602"])


class BehaviourWarnings(unittest.TestCase):
    def risks(self, a, b):
        return " | ".join(pc.behaviour_risks(a, b))

    def test_yaml(self):
        self.assertIn("safe_load", self.risks("import yaml\nd = yaml.load(f)\n", "import yaml\nd = yaml.safe_load(f)\n"))

    def test_eval_to_literal_eval(self):
        self.assertIn("literal_eval", self.risks("r = eval(x)\n", "import ast\nr = ast.literal_eval(x)\n"))

    def test_pickle_to_json(self):
        self.assertIn("JSON", self.risks("import pickle\nd = pickle.loads(b)\n", "import json\nd = json.loads(b)\n"))

    def test_shell_true_removed(self):
        self.assertIn("shell=True", self.risks("import subprocess\nsubprocess.call(c, shell=True)\n",
                                                "import subprocess\nsubprocess.call(c.split())\n"))

    def test_tls_verification(self):
        self.assertIn("TLS", self.risks("import requests\nrequests.get(u, verify=False)\n", "import requests\nrequests.get(u)\n"))

    def test_env_without_default_warns(self):
        self.assertIn("environment", self.risks("k = 'abc'\n", "import os\nk = os.environ['KEY']\n"))

    def test_env_with_default_is_quiet(self):
        self.assertEqual(self.risks("t = 5\n", "import os\nt = int(os.getenv('T', '5'))\n"), "")

    def test_secret_kept_as_default(self):
        out = self.risks("token = 'hardcoded-token-12345'\n", "import os\ntoken = os.getenv('API_TOKEN', 'hardcoded-token-12345')\n")
        self.assertIn("still exposed", out)

    def test_gettempdir_is_not_a_real_fix(self):
        out = self.risks("p = open('/tmp/x', 'w')\n", "import tempfile\np = open(tempfile.gettempdir() + '/x', 'w')\n")
        self.assertIn("/tmp", out)

    def test_clean_change_has_no_warning(self):
        self.assertEqual(self.risks("def f(x):\n    return x + 1\n", "def f(x):\n    return x + 2\n"), "")

    def test_unparsable_code_gives_no_crash(self):
        self.assertEqual(pc.behaviour_risks("def f(:\n", "def f():\n    pass\n"), [])


class LinesChanged(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(pc.lines_changed("a\nb\nc\n", "a\nb\nc\n"), 0)
        self.assertGreater(pc.lines_changed("a\nb\nc\n", "a\nX\nc\n"), 0)


class WorkspaceScan(unittest.TestCase):
    def fake_files(self, n):
        return [types.SimpleNamespace(path=f"f{i}.py", code="x = 1\n" * (i + 1)) for i in range(n)]

    def fake_analyze(self, code, path):
        if path == "f3.py":
            raise RuntimeError("boom")
        tr = types.SimpleNamespace(prediction="safe", confidence=0.9)
        return types.SimpleNamespace(bandit_findings=[], transformer=tr, chunks_analyzed=1)

    def test_same_result_with_1_or_4_workers(self):
        a, _ = scan_files(self.fake_files(8), self.fake_analyze, lambda f: True, workers=1)
        b, _ = scan_files(self.fake_files(8), self.fake_analyze, lambda f: True, workers=4)
        strip = lambda rows: [(r["path"], r["verdict"], r["error"] is None) for r in rows]
        self.assertEqual(strip(a), strip(b))

    def test_one_bad_file_does_not_break_the_scan(self):
        rows, _ = scan_files(self.fake_files(6), self.fake_analyze, lambda f: True, workers=3)
        self.assertEqual(len(rows), 6)
        self.assertEqual(sum(r["error"] is not None for r in rows), 1)

    def test_import_notices_do_not_make_a_file_vulnerable(self):
        notice = types.SimpleNamespace(test_id="B404", line=1, severity="LOW", issue_text="import")
        tr = types.SimpleNamespace(prediction="safe", confidence=0.9)
        fn = lambda code, path: types.SimpleNamespace(bandit_findings=[notice], transformer=tr, chunks_analyzed=1)
        rows, _ = scan_files(self.fake_files(1), fn, lambda f: not f.test_id.startswith("B4"), workers=1)
        self.assertEqual(rows[0]["verdict"], "safe")


try:
    import torch  # fast_analysis imports torch at the top
    from fast_analysis import chunk_code
    HAVE_TORCH = True
except Exception:
    HAVE_TORCH = False


@unittest.skipUnless(HAVE_TORCH, "torch not installed here")
class Chunking(unittest.TestCase):
    count = staticmethod(lambda lines: [max(1, len(l.split())) for l in lines])

    def test_empty(self):
        self.assertEqual(chunk_code("", self.count), [])
        self.assertEqual(chunk_code("   \n\n", self.count), [])

    def test_every_line_is_covered_and_in_order(self):
        code = "\n".join(f"def f{i}(x):\n    return x + {i}\n" for i in range(30))
        chunks = chunk_code(code, self.count, budget=40)
        self.assertGreater(len(chunks), 1)
        starts = [c.start_line for c in chunks]
        self.assertEqual(starts, sorted(starts))
        self.assertEqual(chunks[0].start_line, 1)

    def test_broken_code_still_chunks(self):
        chunks = chunk_code("def f(:\n    pass\n" * 10, self.count, budget=20)
        self.assertGreater(len(chunks), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
