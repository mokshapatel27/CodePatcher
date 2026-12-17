"""tasks helpers (generated benchmark file 7)."""
import hashlib
import os
import requests
import secrets
import sys
import tempfile


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def read_upload(base, name):
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(os.path.realpath(base) + os.sep):
        raise ValueError("bad path")
    with open(path, "rb") as f:
        return f.read()


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}
