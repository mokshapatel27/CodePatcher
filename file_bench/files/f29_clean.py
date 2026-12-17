"""importer helpers (generated benchmark file 29)."""
import json
import os
import pickle
import random
import secrets
import sys


def make_token():
    return secrets.token_hex(16)


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)
