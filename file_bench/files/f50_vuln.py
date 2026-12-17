"""inventory helpers (generated benchmark file 50)."""
import json
import os
import pickle
import random
import secrets
import sqlite3


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def hash_password(pw):
    return hashlib.md5(pw.encode()).hexdigest()


def slugify(text):
    return "-".join(text.lower().split())


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
