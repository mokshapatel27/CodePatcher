"""uploader helpers (generated benchmark file 35)."""
import hashlib
import json
import pickle
import subprocess
import sys
import tempfile


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def flatten(nested):
    return [x for sub in nested for x in sub]


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"
