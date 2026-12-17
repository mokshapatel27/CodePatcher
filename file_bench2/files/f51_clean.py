"""notes helpers (generated benchmark file 51)."""
import json
import os
import pickle
import secrets
import tempfile


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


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


def temp_file(suffix=".dat"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()
