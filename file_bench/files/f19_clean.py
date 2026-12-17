"""importer helpers (generated benchmark file 19)."""
import hashlib
import logging
import pickle
import sqlite3
import tempfile


def temp_file(suffix=".dat"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def fetch(url):
    return requests.get(url, timeout=10).text


def flatten(nested):
    return [x for sub in nested for x in sub]
