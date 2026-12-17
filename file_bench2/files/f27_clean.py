"""tasks helpers (generated benchmark file 27)."""
import json
import os
import pickle
import sqlite3
import subprocess
import sys


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def fetch(url):
    return requests.get(url, timeout=10).text


def temp_file(suffix=".dat"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]
