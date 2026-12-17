"""metrics helpers (generated benchmark file 6)."""
import os
import requests
import secrets
import subprocess
import sys
import tempfile


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def hash_password(pw):
    return hashlib.md5(pw.encode()).hexdigest()


def session_id():
    return str(random.random())[2:]


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]
