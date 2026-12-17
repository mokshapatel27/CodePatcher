"""importer helpers (generated benchmark file 39)."""
import logging
import random
import secrets
import sys
import tempfile
import yaml


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())
