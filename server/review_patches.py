"""
review_patches.py - YOU are the judge: look at random patches from repair_results.jsonl and score them.

"validation passed" only means Bandit/Semgrep are satisfied and the code still parses. This script adds the
human check, so the report can say "X of 20 passed AND were judged correct by a person".

    python review_patches.py --n 20          # shows one patch at a time, type y / n / s (skip) / q (quit)
    python review_patches.py --summary       # print the human-checked rate from what is already saved
Answers are saved in review_scores.json, so you can stop and continue.

Answers:  y = correct   p = partial (fixes the flagged issue but incomplete, or changes behaviour)   n = wrong
"""
import argparse, difflib, json, os, random

ap = argparse.ArgumentParser()
ap.add_argument("--results", default="repair_results.jsonl")
ap.add_argument("--scores", default="review_scores.json")
ap.add_argument("--n", type=int, default=20)
ap.add_argument("--summary", action="store_true")
a = ap.parse_args()

scores = json.load(open(a.scores)) if os.path.exists(a.scores) else {}


def summary():
    yes = sum(v == "y" for v in scores.values())
    part = sum(v == "p" for v in scores.values())
    no = sum(v == "n" for v in scores.values())
    tot = yes + part + no
    print(f"\nhuman-checked patches: {tot}  |  correct: {yes}  |  partial: {part}  |  wrong: {no}")
    if tot:
        print(f"fully correct: {100 * yes / tot:.0f}%   correct or partial: {100 * (yes + part) / tot:.0f}%")


if a.summary:
    summary()
    raise SystemExit

rows = [json.loads(l) for l in open(a.results, encoding="utf-8")]
patched = [r for r in rows if r["status"] == "patched" and r["validation_passed"] and str(r["id"]) not in scores]
random.Random(7).shuffle(patched)
print(f"{len(patched)} patches left to review (only ones that PASSED validation). Judge each one:")
print("  y = correct and safe fix, same behaviour")
print("  p = partial: fixes the flagged issue but is incomplete, or changes behaviour (exception type, data format...)")
print("  n = wrong / hides the warning / breaks the function     s = skip     q = quit\n")

for k, r in enumerate(patched[:a.n], 1):
    diff = difflib.unified_diff(r["original"].splitlines(), r["patched"].splitlines(), "original", "patched", lineterm="", n=2)
    print("=" * 72)
    print(f"[{k}/{min(a.n, len(patched))}]  #{r['id']}  {r['cwe']}  (validation said: passed, attempts={r['attempts']})")
    if r.get("targets"):
        print("Bandit rules that were targeted:", ", ".join(r["targets"]), "  <- judge the fix against THESE")
    print("\n".join(diff))
    if r["warnings"]:
        print("warnings:", r["warnings"])
    while True:
        ans = input("correct fix? [y/p/n/s/q]: ").strip().lower()
        if ans in ("y", "p", "n", "s", "q"):
            break
    if ans == "q":
        break
    if ans != "s":
        scores[str(r["id"])] = ans
        json.dump(scores, open(a.scores, "w"))
summary()   