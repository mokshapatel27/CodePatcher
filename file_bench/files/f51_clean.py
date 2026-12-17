"""notes helpers (generated benchmark file 51)."""
import json
import os
import pickle
import sqlite3
import subprocess
import tempfile


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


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


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def slugify(text):
    return "-".join(text.lower().split())
