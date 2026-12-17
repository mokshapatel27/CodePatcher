"""billing helpers (generated benchmark file 28)."""
import json
import os
import pickle
import requests
import secrets
import tempfile


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def flatten(nested):
    return [x for sub in nested for x in sub]


def restore(blob):
    return pickle.loads(blob)


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def save_with_open_perms(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o777)
