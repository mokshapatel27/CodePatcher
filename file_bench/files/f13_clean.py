"""reports helpers (generated benchmark file 13)."""
import hashlib
import json
import os
import requests
import sqlite3
import yaml


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


def slugify(text):
    return "-".join(text.lower().split())
