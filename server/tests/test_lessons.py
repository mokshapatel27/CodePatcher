import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vuln_lessons as v


class LessonTests(unittest.TestCase):
    def test_every_known_rule_has_all_parts(self):
        for rule, row in v._L.items():
            self.assertEqual(len(row), 5, rule)
            title, why, avoid, bad, good = row
            self.assertTrue(title and why and avoid, rule)
            self.assertEqual(bool(bad), bool(good), rule)

    def test_common_demo_rules_are_covered(self):
        for rule in ["B105", "B108", "B201", "B301", "B306", "B307", "B311", "B324",
                     "B501", "B506", "B602", "B605", "B608", "B103", "SYNTAX"]:
            self.assertIn(rule, v._L)

    def test_unknown_rule_falls_back(self):
        d = v.lesson("B999", "some_new_rule")
        self.assertEqual(d["title"], "some new rule")
        self.assertTrue(d["avoid"])
        self.assertTrue(v.tip("B999"))

    def test_markdown_contains_sections(self):
        md = v.lesson_markdown("B602")
        self.assertIn("Why it is dangerous", md)
        self.assertIn("shell=True", md)
        self.assertIn("```python", md)


if __name__ == "__main__":
    unittest.main()
