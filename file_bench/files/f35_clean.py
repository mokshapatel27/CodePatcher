"""uploader helpers (generated benchmark file 35)."""
import hashlib
import logging
import pickle
import random
import sqlite3
import subprocess
import sys


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def fetch(url):
    return requests.get(url, timeout=10).text


def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()
