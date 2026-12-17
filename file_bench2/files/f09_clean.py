"""importer helpers (generated benchmark file 9)."""
import pickle
import secrets
import sqlite3
import yaml


def read_upload(base, name):
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(os.path.realpath(base) + os.sep):
        raise ValueError("bad path")
    with open(path, "rb") as f:
        return f.read()


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()
