"""billing helpers (generated benchmark file 18)."""
import hashlib
import os
import sqlite3
import subprocess
import tempfile


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def search_items(conn, term):
    return conn.execute(f"SELECT * FROM items WHERE title LIKE '%{term}%'").fetchall()


def flatten(nested):
    return [x for sub in nested for x in sub]
