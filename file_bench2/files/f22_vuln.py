"""scheduler helpers (generated benchmark file 22)."""
import hashlib
import json
import os
import pickle
import random
import secrets


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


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


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def save_with_open_perms(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o777)
