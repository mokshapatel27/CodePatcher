"""
file_bench_eval.py - runs the whole system (Bandit + model, through the running server) on the 60 benchmark files.

Needs the server running (model v7).      python file_bench_eval.py

Verdict rules declared BEFORE running (the model probability p is the server's own score):
    R1  deployed rule : any Bandit finding (except import notices)           OR  p >= 0.55
    R2  Bandit Medium/High only                                               OR  p >= 0.55
    R3  Bandit Medium/High only                                               OR  p >= 0.85
The rule is chosen on the 30 DEV files only (best accuracy; ties go to the earlier rule).
The 30 TEST files are then reported once, for that rule. Bandit-only and model-only are shown for transparency.
"""
import json, os, sys, urllib.request

URL = "http://127.0.0.1:8000/analyze"
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, "files")
labels = json.load(open(os.path.join(HERE, "labels.json")))


def analyze(code, name):
    body = json.dumps({"code": code, "filename": name}).encode("utf-8")
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=300))


def features(r):
    f = [x for x in r["bandit_findings"] if not (x["test_id"].startswith("B4") and 401 <= int(x["test_id"][1:]) <= 415)]
    tr = r["transformer"]
    p = tr["confidence"] if tr["prediction"] == "vulnerable" else 1.0 - tr["confidence"]
    return {"any_bandit": bool(f), "mh_bandit": any(x["severity"].upper() in ("MEDIUM", "HIGH") for x in f),
            "p": p, "rules": sorted({x["test_id"] for x in f})}


RULES = {
    "R1 deployed (any Bandit OR model>=0.55)": lambda f: f["any_bandit"] or f["p"] >= 0.55,
    "R2 (Bandit Med/High OR model>=0.55)":     lambda f: f["mh_bandit"] or f["p"] >= 0.55,
    "R3 (Bandit Med/High OR model>=0.85)":     lambda f: f["mh_bandit"] or f["p"] >= 0.85,
}
# R4 was added AFTER the first 60 files were seen: it drops the two Low subprocess advisories (B603, B607) from the
# verdict. It is therefore confirmed only on a FRESH benchmark (file_bench2); it is the rule now built into main_v2.py.
R4 = ("R4 (Bandit except B603/B607 OR model>=0.55)", lambda f: any(r not in ("B603", "B607") for r in f["rules"]) or f["p"] >= 0.55)
EXTRA = {
    "Bandit only (any finding)":   lambda f: f["any_bandit"],
    "Bandit only (Med/High)":      lambda f: f["mh_bandit"],
    "Model only (>=0.55)":         lambda f: f["p"] >= 0.55,
}


def score(rule, rows):
    tp = sum(1 for r in rows if r["y"] and rule(r["f"]))
    fn = sum(1 for r in rows if r["y"] and not rule(r["f"]))
    fp = sum(1 for r in rows if not r["y"] and rule(r["f"]))
    tn = sum(1 for r in rows if not r["y"] and not rule(r["f"]))
    n = tp + fn + fp + tn
    return {"acc": (tp + tn) / n, "recall": tp / max(1, tp + fn), "prec": tp / max(1, tp + fp), "tp": tp, "fn": fn, "fp": fp, "tn": tn}


def show(name, s):
    print(f"  {name:42s} acc {s['acc']:.3f}  recall {s['recall']:.3f}  precision {s['prec']:.3f}   (TP {s['tp']} FN {s['fn']} FP {s['fp']} TN {s['tn']})")


rows = []
for m in labels:
    code = open(os.path.join(FILES, m["file"]), encoding="utf-8").read()
    rows.append({"file": m["file"], "y": m["label"] == "vulnerable", "split": m["split"], "f": features(analyze(code, m["file"]))})
dev = [r for r in rows if r["split"] == "dev"]
test = [r for r in rows if r["split"] == "test"]

print("\n=== DEV files (30) - used only to choose the rule ===")
for k, rule in {**RULES, **EXTRA}.items():
    show(k, score(rule, dev))
chosen = max(RULES.items(), key=lambda kv: (round(score(kv[1], dev)["acc"], 6), -list(RULES).index(kv[0])))
print(f"\nCHOSEN on dev: {chosen[0]}")

print("\n=== TEST files (30) - reported once ===")
for k, rule in {**RULES, **EXTRA}.items():
    show(k + ("   <== chosen" if k == chosen[0] else ""), score(rule, test))

print("\n=== ALL files, chosen rule ===")
show(chosen[0], score(chosen[1], rows))
print("\n=== ALL files, every rule (R4 included) ===")
for k, rule in {**RULES, R4[0]: R4[1], **EXTRA}.items():
    show(k, score(rule, rows))

print("\nMistakes of the chosen rule (file, truth, Bandit rules, model p):")
for r in rows:
    if chosen[1](r["f"]) != r["y"]:
        print(f"  {r['file']:18s} truth={'vulnerable' if r['y'] else 'clean':10s} bandit={r['f']['rules']} p={r['f']['p']:.2f}")
json.dump(rows, open(os.path.join(HERE, "file_bench_results.json"), "w"), indent=1)
print("\nsaved file_bench_results.json")
