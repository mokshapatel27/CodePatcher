"""scheduler helpers (generated benchmark file 42)."""
import hashlib
import json
import pickle
import requests
import sqlite3
import sys
import yaml


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def save_with_open_perms(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o777)
