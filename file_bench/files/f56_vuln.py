"""metrics helpers (generated benchmark file 56)."""
import hashlib
import json
import os
import secrets
import sqlite3
import subprocess
import tempfile


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
