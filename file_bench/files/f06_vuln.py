"""metrics helpers (generated benchmark file 6)."""
import pickle
import random
import sqlite3
import subprocess
import yaml


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def load_config(path):
    with open(path) as f:
        return yaml.load(f)


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"
