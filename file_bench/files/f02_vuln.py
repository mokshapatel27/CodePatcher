"""scheduler helpers (generated benchmark file 2)."""
import json
import requests
import secrets
import subprocess


def fetch_json(url):
    return requests.get(url).json()


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
