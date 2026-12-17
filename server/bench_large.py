"""
bench_large.py - time POST /analyze on generated files of different sizes.

Run it BEFORE and AFTER swapping in the new main_v2.py to get a real before/after table.
The server must be running on port 8000.

    python bench_large.py
    python bench_large.py --url http://127.0.0.1:8000/analyze --sizes 50 200 500 1000
"""
import argparse
import json
import statistics
import time
import urllib.request

SAFE_FN = '''def add_{i}(a, b):
    total = a + b
    return total * {i}
'''

VULN_FN = '''def run_{i}(user_input):
    import subprocess
    subprocess.call("ls " + user_input, shell=True)
'''


def make_file(n_functions: int) -> str:
    parts = ["import os\n"]
    for i in range(n_functions):
        # one vulnerable function for every 10 safe ones, placed deep in the file
        parts.append((VULN_FN if i % 10 == 7 else SAFE_FN).format(i=i))
    return "\n".join(parts)


def post(url: str, code: str):
    body = json.dumps({"code": code, "filename": "bench.py"}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    return time.perf_counter() - t0, data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8000/analyze")
    ap.add_argument("--sizes", type=int, nargs="+", default=[10, 100, 300, 600])
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()

    print(f"{'functions':>9} {'lines':>6} {'1st call s':>10} {'repeat s (median)':>18} "
          f"{'edit 1 fn s':>12} {'chunks':>7} {'bandit':>7} {'ml verdict':>11}")
    for n in args.sizes:
        code = make_file(n)
        lines = code.count("\n") + 1
        first, data = post(args.url, code)

        reps = [post(args.url, code)[0] for _ in range(args.repeats)]

        # simulate the user editing ONE function (what happens on most keystrokes)
        edited = code.replace("total = a + b", "total = a + b + 0", 1)
        edit_t, _ = post(args.url, edited)

        print(f"{n:>9} {lines:>6} {first:>10.2f} {statistics.median(reps):>18.2f} "
              f"{edit_t:>12.2f} {data.get('chunks_analyzed', '-'):>7} "
              f"{len(data['bandit_findings']):>7} {data['transformer']['prediction']:>11}")


if __name__ == "__main__":
    main()
