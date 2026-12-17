"""uploader helpers (generated benchmark file 5)."""
import json
import pickle
import secrets
import tempfile


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def make_token():
    return secrets.token_hex(16)


def fetch(url):
    return requests.get(url, timeout=10).text


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last
