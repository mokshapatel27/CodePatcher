"""billing helpers (generated benchmark file 18)."""
import requests
import sqlite3
import subprocess
import yaml


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def fetch_json(url):
    return requests.get(url).json()


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
