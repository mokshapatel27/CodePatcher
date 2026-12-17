"""uploader helpers (generated benchmark file 25)."""
import hashlib
import os
import requests
import sqlite3
import sys
import tempfile
import yaml


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
