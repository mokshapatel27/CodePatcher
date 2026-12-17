"""inventory helpers (generated benchmark file 20)."""
import json
import random
import secrets
import sqlite3
import tempfile
import yaml


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def flatten(nested):
    return [x for sub in nested for x in sub]
