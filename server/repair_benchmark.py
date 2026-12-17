"""
repair_benchmark.py - measure how often /patch really fixes code, on many functions.

Takes the vulnerable functions from pairs.jsonl (the 'vulnerable' field), asks the server what Bandit
finds, asks /patch to fix those findings, and records whether the patch passed validation:
   first-try pass rate  = the first patch already passed (no repair round needed)
   final pass rate      = passed after the self-repair rounds
Only functions that Bandit actually flags are counted (the others have nothing to fix).

RESUMABLE: every result is appended to repair_results.jsonl; run it again and it continues.
Groq's free tier has a daily limit, so run it in chunks:   python repair_benchmark.py --n 30

    python repair_benchmark.py --pairs pairs.jsonl --n 30
    python repair_benchmark.py --report            # just print the table from what is already saved
Server must be running on port 8000.
"""
import argparse, collections, json, os, random, re, time, urllib.error, urllib.request

NON_FIXABLE = re.compile(r"^B4(0[1-9]|1[0-5])$")


def post(url, payload, timeout=300):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def report(path):
    rows = [json.loads(l) for l in open(path, encoding="utf-8")] if os.path.exists(path) else []
    done = [r for r in rows if r["status"] == "patched"]
    skipped = [r for r in rows if r["status"] == "no_bandit_finding"]
    if not rows:
        print("no results yet")
        return
    n = len(done)
    print(f"\nfunctions tried: {len(rows)}  |  Bandit found nothing to fix: {len(skipped)}  |  patched: {n}")
    if n == 0:
        return
    first = sum(r["first_attempt_passed"] for r in done)
    final = sum(r["validation_passed"] for r in done)
    needed_repair = sum(r["validation_passed"] and not r["first_attempt_passed"] for r in done)
    print(f"first-try pass rate : {first}/{n} = {100 * first / n:.1f}%")
    print(f"final pass rate     : {final}/{n} = {100 * final / n:.1f}%   (after up to 2 repair rounds)")
    print(f"saved by the repair : {needed_repair} functions")
    print(f"avg attempts        : {sum(r['attempts'] for r in done) / n:.2f}")
    times = sorted(r["seconds"] for r in done)
    print(f"time per function   : median {times[n // 2]:.1f}s, max {times[-1]:.1f}s")
    print(f"api broken/syntax   : {sum(not r['api_preserved'] for r in done)} / {sum(not r['syntax_ok'] for r in done)}")
    by = collections.defaultdict(lambda: [0, 0])
    for r in done:
        by[r["cwe"]][0] += 1
        by[r["cwe"]][1] += r["validation_passed"]
    print("\nper weakness (passed/tried):")
    for cwe, (t, p) in sorted(by.items()):
        print(f"  {cwe:9s} {p}/{t}")
    fails = [r for r in done if not r["validation_passed"]]
    if fails:
        print("\nwhy the failures failed (first warning):")
        for w, c in collections.Counter((r["warnings"] or ["?"])[0][:90] for r in fails).most_common(6):
            print(f"  {c}x {w}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", default="pairs.jsonl")
    ap.add_argument("--out", default="repair_results.jsonl")
    ap.add_argument("--server", default="http://127.0.0.1:8000")
    ap.add_argument("--n", type=int, default=30, help="how many NEW functions to try in this run")
    ap.add_argument("--exclude-cwe", nargs="*", default=[])
    ap.add_argument("--sleep", type=float, default=2.0)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        return report(a.out)

    pairs = [json.loads(l) for l in open(a.pairs, encoding="utf-8")]
    done_ids = set()
    if os.path.exists(a.out):
        done_ids = {json.loads(l)["id"] for l in open(a.out, encoding="utf-8")}
    todo = [i for i, p in enumerate(pairs) if i not in done_ids and p["cwe"] not in a.exclude_cwe]
    random.Random(1).shuffle(todo)          # fixed order: the sample is mixed across weaknesses and repeatable
    print(f"{len(done_ids)} already done, {len(todo)} left; running up to {a.n}")

    ran = 0
    for i in todo:
        if ran >= a.n:
            break
        p = pairs[i]
        code = p["vulnerable"].rstrip("\n") + "\n"
        try:
            an = post(a.server + "/analyze", {"code": code, "filename": "bench.py"})
            findings = [f for f in an["bandit_findings"] if not NON_FIXABLE.match(f["test_id"])]
            row = {"id": i, "cwe": p["cwe"]}
            if not findings:
                row["status"] = "no_bandit_finding"
            else:
                t0 = time.perf_counter()
                r = post(a.server + "/patch", {"code": code, "findings": findings, "filename": "bench.py"})
                row.update(status="patched", seconds=round(time.perf_counter() - t0, 2),
                           validation_passed=r["validation_passed"], first_attempt_passed=r["first_attempt_passed"],
                           attempts=r["attempts"], targets=sorted({f["test_id"] for f in findings}), syntax_ok=r["syntax_ok"], api_preserved=r["api_preserved"],
                           warnings=r["warnings"], model=r["model_used"], patched=r["patched_code"], original=code)
                ran += 1
                time.sleep(a.sleep)
        except urllib.error.HTTPError as e:
            body = e.read().decode()[:200]
            print(f"stopped at #{i}: HTTP {e.code} {body}\n(probably the free API limit - run again later, it resumes)")
            break
        except Exception as e:
            print(f"stopped at #{i}: {type(e).__name__}: {e}")
            break
        with open(a.out, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(f"#{i:3d} {p['cwe']:9s} {row['status']:18s}" + (
            f" first={row['first_attempt_passed']} final={row['validation_passed']} attempts={row['attempts']}"
            if row["status"] == "patched" else ""))
    report(a.out)


if __name__ == "__main__":
    main()