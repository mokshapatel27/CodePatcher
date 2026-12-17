"""scheduler helpers (generated benchmark file 52)."""
import hashlib
import json
import random
import requests
import sqlite3
import subprocess
import sys


def start(app):
    app.run(host="0.0.0.0", debug=True)


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0
