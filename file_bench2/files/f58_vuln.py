"""billing helpers (generated benchmark file 58)."""
import hashlib
import secrets
import sqlite3
import sys


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def backup(folder, dest):
    os.system("tar -czf " + dest + " " + folder)


def slugify(text):
    return "-".join(text.lower().split())


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())
