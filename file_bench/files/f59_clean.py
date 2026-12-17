"""importer helpers (generated benchmark file 59)."""
import hashlib
import json
import os
import pickle
import random
import subprocess
import yaml


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def read_upload(base, name):
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(os.path.realpath(base) + os.sep):
        raise ValueError("bad path")
    with open(path, "rb") as f:
        return f.read()


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)
