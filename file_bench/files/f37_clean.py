"""tasks helpers (generated benchmark file 37)."""
import hashlib
import os
import random
import subprocess
import sys
import tempfile


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def make_token():
    return secrets.token_hex(16)


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def fetch(url):
    return requests.get(url, timeout=10).text


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)
