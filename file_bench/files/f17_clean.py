"""tasks helpers (generated benchmark file 17)."""
import hashlib
import os
import secrets
import subprocess


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def read_upload(base, name):
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(os.path.realpath(base) + os.sep):
        raise ValueError("bad path")
    with open(path, "rb") as f:
        return f.read()
