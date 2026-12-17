"""notes helpers (generated benchmark file 21)."""
import json
import secrets
import sqlite3
import sys
import yaml


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)
