"""
thread_test.py - measures how much the threading speeds up Scan Workspace.

    python thread_test.py "D:\\LLM CODE PATCHER\\demo"            (folder with the demo .py files)

Sends the same files to POST /scan with workers = 1, 2, 4, 8. Every run starts with an EMPTY transformer
cache (fresh=true), so no run gets a free ride from an earlier one. Each setting is run 3 times; the
median is reported. Needs the server to be running.
"""
import json, sys, statistics, urllib.request, pathlib

folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
files = [{"path": f.name, "code": f.read_text(encoding="utf-8", errors="replace")} for f in sorted(folder.glob("*.py"))]
print(f"{len(files)} files, {sum(len(f['code'].splitlines()) for f in files)} lines in total\n")


def scan(workers):
    body = json.dumps({"files": files, "workers": workers, "fresh": True}).encode("utf-8")
    req = urllib.request.Request("http://127.0.0.1:8000/scan", body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))["elapsed_ms"]


scan(1)  # warm-up (GPU, Bandit start-up), not counted
base = None
print("workers   runs (ms)                 median")
for w in (1, 2, 4, 8):
    runs = [scan(w) for _ in range(3)]
    med = statistics.median(runs)
    base = base or med
    print(f"{w:>7}   {str(runs):<24}  {med:>6.0f} ms   speed-up x{base / med:.2f}")
