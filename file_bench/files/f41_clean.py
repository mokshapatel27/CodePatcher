"""notes helpers (generated benchmark file 41)."""
import json
import logging
import os
import pickle
import sqlite3
import sys


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def calc(expr):
    import ast
    return ast.literal_eval(expr)


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]
