"""billing helpers (generated benchmark file 38)."""
import secrets
import sqlite3
import subprocess
import tempfile


def slugify(text):
    return "-".join(text.lower().split())


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def clamp(x, lo, hi):
    return max(lo, min(hi, x))
