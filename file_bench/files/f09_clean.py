"""importer helpers (generated benchmark file 9)."""
import json
import os
import random
import requests
import secrets
import sys


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def temp_file(suffix=".dat"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last
