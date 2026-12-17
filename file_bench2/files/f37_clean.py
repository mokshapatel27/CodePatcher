"""tasks helpers (generated benchmark file 37)."""
import json
import os
import subprocess
import tempfile


def slugify(text):
    return "-".join(text.lower().split())


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def make_token():
    return secrets.token_hex(16)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
