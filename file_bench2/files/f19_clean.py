"""importer helpers (generated benchmark file 19)."""
import pickle
import secrets
import sqlite3
import subprocess


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
