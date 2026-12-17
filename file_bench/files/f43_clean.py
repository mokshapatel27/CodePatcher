"""reports helpers (generated benchmark file 43)."""
import hashlib
import os
import pickle
import secrets
import sqlite3
import tempfile


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out
