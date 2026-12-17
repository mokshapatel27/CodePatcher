"""
make_file_bench.py - builds the FILE-LEVEL benchmark: 60 realistic Python files, 30 vulnerable + 30 clean.

Written down BEFORE any detector is run on it. Rules (fixed):
  * a file is VULNERABLE if it contains at least one function from the VULN pool; otherwise CLEAN
  * clean files contain ordinary helpers AND the SECURE version of the same patterns (parameterised SQL,
    subprocess with a list, safe_load, timeout, sha256, ...), so "quiet on safe code" is really tested
  * 30 files are 'dev' (used only to choose between the pre-declared verdict rules), 30 are 'test' (reported once)
  * seeded, so everybody gets identical files:   python make_file_bench.py
"""
import json, os, random, sys

HEADER = ["import os", "import sys", "import json", "import logging", "import sqlite3", "import subprocess",
          "import hashlib", "import tempfile", "import yaml", "import pickle", "import requests", "import random", "import secrets"]

# ---------- ordinary helpers (clean) ----------
CLEAN = [
"""def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")""",
"""def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]""",
"""def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\\n") for line in f]""",
"""def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0""",
"""def slugify(text):
    return "-".join(text.lower().split())""",
"""class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]""",
"""def clamp(x, lo, hi):
    return max(lo, min(hi, x))""",
"""def to_celsius(f):
    return (f - 32) * 5.0 / 9.0""",
"""def merge(a, b):
    out = dict(a)
    out.update(b)
    return out""",
"""def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True""",
"""def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts""",
"""def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)""",
"""def flatten(nested):
    return [x for sub in nested for x in sub]""",
"""def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB\"""",
"""def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last""",
"""def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)""",
"""def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)""",
"""class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()""",
"""def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a""",
"""def title_case(name):
    return " ".join(p.capitalize() for p in name.split())""",
"""def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]""",
"""def matrix_transpose(m):
    return [list(r) for r in zip(*m)]""",
"""def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default""",
]

# ---------- vulnerable functions (each is a classic, realistic mistake) ----------
VULN = [
"""def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = '%s'" % name)
    return cur.fetchone()""",
"""def search_items(conn, term):
    return conn.execute(f"SELECT * FROM items WHERE title LIKE '%{term}%'").fetchall()""",
"""def backup(folder, dest):
    os.system("tar -czf " + dest + " " + folder)""",
"""def ping(host):
    return subprocess.check_output("ping -c 1 " + host, shell=True).decode()""",
"""def run_user_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout""",
"""def load_state(path):
    with open(path, "rb") as f:
        return pickle.load(f)""",
"""def restore(blob):
    return pickle.loads(blob)""",
"""def load_config(path):
    with open(path) as f:
        return yaml.load(f)""",
"""def calc(expr):
    return eval(expr)""",
"""def hash_password(pw):
    return hashlib.md5(pw.encode()).hexdigest()""",
"""def file_checksum(data):
    return hashlib.sha1(data).hexdigest()""",
"""def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))""",
"""def session_id():
    return str(random.random())[2:]""",
"""def fetch(url):
    return requests.get(url, verify=False).text""",
"""def fetch_json(url):
    return requests.get(url).json()""",
"""def temp_name(suffix=".dat"):
    return tempfile.mktemp(suffix=suffix)""",
"""DB_PASSWORD = "admin123"

def connect():
    return sqlite3.connect("app.db", timeout=5)""",
"""API_TOKEN = "sk-live-5f3a9c1d77"

def auth_header():
    return {"Authorization": "Bearer " + API_TOKEN}""",
"""def read_upload(base, name):
    with open(os.path.join(base, name), "rb") as f:
        return f.read()""",
"""def save_with_open_perms(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o777)""",
"""def start(app):
    app.run(host="0.0.0.0", debug=True)""",
"""def check_admin(user):
    assert user.get("role") == "admin"
    return True""",
"""def render(name):
    return "<html><body>Hello " + name + "</body></html>\"""",
]

# ---------- secure versions of the same ideas (only used in CLEAN files) ----------
SECURE = [
"""def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()""",
"""def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)""",
"""def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout""",
"""def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)""",
"""def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()""",
"""def file_checksum(data):
    return hashlib.sha256(data).hexdigest()""",
"""def make_token():
    return secrets.token_hex(16)""",
"""def fetch(url):
    return requests.get(url, timeout=10).text""",
"""def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()""",
"""def temp_file(suffix=".dat"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path""",
"""def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)""",
"""def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}""",
"""def read_upload(base, name):
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(os.path.realpath(base) + os.sep):
        raise ValueError("bad path")
    with open(path, "rb") as f:
        return f.read()""",
"""def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)""",
"""def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True""",
"""def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>\"""",
"""def calc(expr):
    import ast
    return ast.literal_eval(expr)""",
"""def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)""",
]

THEMES = ["inventory", "notes", "scheduler", "reports", "mailer", "uploader", "metrics", "tasks", "billing", "importer"]


def build(rng, vulnerable, k):
    n_clean = rng.randint(3, 6)
    parts = rng.sample(CLEAN, n_clean)
    if vulnerable:
        parts += rng.sample(VULN, rng.choice([1, 1, 2]))
    else:
        parts += rng.sample(SECURE, rng.choice([2, 3, 4]))
    rng.shuffle(parts)
    head = rng.sample(HEADER, rng.randint(4, 7))
    theme = THEMES[k % len(THEMES)]
    body = f'"""{theme} helpers (generated benchmark file {k})."""\n' + "\n".join(sorted(set(head))) + "\n\n\n" + "\n\n\n".join(parts) + "\n"
    return body


def main(out="files", seed=20261025):
    rng = random.Random(seed)
    os.makedirs(out, exist_ok=True)
    meta = []
    for k in range(60):
        vulnerable = (k % 2 == 0)
        split = "dev" if (k // 2) % 2 == 0 else "test"
        name = f"f{k:02d}_{'vuln' if vulnerable else 'clean'}.py"
        open(os.path.join(out, name), "w", encoding="utf-8").write(build(rng, vulnerable, k))
        meta.append({"file": name, "label": "vulnerable" if vulnerable else "clean", "split": split})
    json.dump(meta, open("labels.json", "w"), indent=1)
    print(f"{len(meta)} files written to {out}/  (labels.json has the ground truth)")
    for sp in ("dev", "test"):
        m = [x for x in meta if x["split"] == sp]
        print(sp, len(m), "files:", sum(x["label"] == "vulnerable" for x in m), "vulnerable /", sum(x["label"] == "clean" for x in m), "clean")


if __name__ == "__main__":
    # python make_file_bench.py                      -> the original benchmark (seed 20261025)
    # python make_file_bench.py 20261026 files          -> a fresh benchmark with new random files
    main(sys.argv[2] if len(sys.argv) > 2 else "files", int(sys.argv[1]) if len(sys.argv) > 1 else 20261025)
