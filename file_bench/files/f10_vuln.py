"""inventory helpers (generated benchmark file 10)."""
import hashlib
import json
import os
import random


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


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


def slugify(text):
    return "-".join(text.lower().split())


def session_id():
    return str(random.random())[2:]
