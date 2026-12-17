"""notes helpers (generated benchmark file 11)."""
import hashlib
import json
import logging
import random
import secrets
import subprocess
import tempfile


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def flatten(nested):
    return [x for sub in nested for x in sub]


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


def slugify(text):
    return "-".join(text.lower().split())


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()
