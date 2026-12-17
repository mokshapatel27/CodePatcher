"""
build_v7.py - v6 dataset + ORDINARY neighbouring functions (label: safe)   [rules fixed before training]

Why: v6 only ever saw vulnerable functions and their fixed twins. A real scan is mostly ordinary code, so the
model never learned what "just normal code" looks like.

  Input : final_dataset_v6.csv, context_functions.jsonl (from mine_context.py)
  Output: final_dataset_v7.csv  (v6 rows UNCHANGED + new rows)

New rows (all label 'safe', source 'real_ctx'):
  * repos in the TRAIN bucket  -> split 'train'.  Number added = number of vulnerable TRAIN rows (so the train
    set goes from about 1:1 to about 1:2 vulnerable:safe; the loss is class-weighted). At most --max-per-repo per repo.
  * repos in the held-out bucket (the same hash rule as v6) -> split 'test_ctx'. Used ONLY for the realistic
    scan test; the frozen 74 rows and 'test_real' are untouched.
  * dropped: exact duplicates of any v6 code, and anything with token-Jaccard >= 0.7 to a frozen-test row.

    python build_v7.py
"""
import argparse, hashlib, json, re
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--base", default="final_dataset_v6.csv")
ap.add_argument("--ctx", default="context_functions.jsonl")
ap.add_argument("--out", default="final_dataset_v7.csv")
ap.add_argument("--max-per-repo", type=int, default=15)
ap.add_argument("--test-frac", type=float, default=0.2)
a = ap.parse_args()


def tokens(code):
    return set(re.findall(r"[A-Za-z_]\w+", code))


def jaccard(x, y):
    return len(x & y) / max(1, len(x | y))


def norm(code):
    return re.sub(r"\s+", " ", code).strip()


def repo_bucket(repo, test_frac):       # identical to build_v6.py
    h = int(hashlib.sha1(repo.lower().encode()).hexdigest(), 16) % 1000
    return "test_real" if h < test_frac * 1000 else "train"


base = pd.read_csv(a.base)
frozen_tok = [tokens(c) for c in base[base["split"] == "test"]["code"]]
seen = {norm(c) for c in base["code"]}
n_train_vuln = int(((base["split"] == "train") & (base["safety"].str.lower() == "vulnerable")).sum())
print(f"base rows {len(base)};  vulnerable TRAIN rows {n_train_vuln}")

ctx = [json.loads(l) for l in open(a.ctx, encoding="utf-8") if l.strip()]
stat = dict(total=len(ctx), dup=0, leak=0)
keep_train, keep_test, per_repo = [], [], {}
# deterministic order: by hash of (repo, commit, function)
ctx.sort(key=lambda r: hashlib.md5((r["repo"] + r["commit"] + r["function"]).encode()).hexdigest())
for r in ctx:
    c = r["code"]
    n = norm(c)
    if n in seen:
        stat["dup"] += 1
        continue
    t = tokens(c)
    if any(jaccard(t, f) >= 0.7 for f in frozen_tok):
        stat["leak"] += 1
        continue
    if per_repo.get(r["repo"], 0) >= a.max_per_repo:
        continue
    per_repo[r["repo"]] = per_repo.get(r["repo"], 0) + 1
    seen.add(n)
    (keep_test if repo_bucket(r["repo"], a.test_frac) == "test_real" else keep_train).append(r)
print("context filter:", stat)
print(f"available: train-repo functions {len(keep_train)}, held-out-repo functions {len(keep_test)}")
keep_train = keep_train[:n_train_vuln]


def to_rows(items, split):
    rows = []
    for r in items:
        row = {c: "" for c in base.columns}
        row.update({"code": r["code"], "safety": "safe", "split": split,
                    "group_id": "ctx_" + hashlib.sha1((r["repo"] + r["commit"] + r["function"]).encode()).hexdigest()[:10]})
        for c in base.columns:
            lc = c.lower()
            if lc in ("source", "dataset", "origin"):
                row[c] = "real_ctx"
            elif lc in ("repo", "repository"):
                row[c] = r["repo"]
        rows.append(row)
    return rows


new = pd.DataFrame(to_rows(keep_train, "train") + to_rows(keep_test, "test_ctx"), columns=base.columns)
out = pd.concat([base, new], ignore_index=True)
out.to_csv(a.out, index=False)
print(f"\nadded {len(new)} rows -> total {len(out)}")
print(out.groupby(["split", "safety"]).size().to_string())
print("saved", a.out)
