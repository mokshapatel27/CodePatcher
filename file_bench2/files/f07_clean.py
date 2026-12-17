"""tasks helpers (generated benchmark file 7)."""
import json
import os
import requests
import secrets
import sqlite3
import subprocess
import tempfile


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}
