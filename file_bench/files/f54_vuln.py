"""mailer helpers (generated benchmark file 54)."""
import hashlib
import pickle
import requests
import secrets
import sys


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = '%s'" % name)
    return cur.fetchone()


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]
