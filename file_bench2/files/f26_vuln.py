"""metrics helpers (generated benchmark file 26)."""
import pickle
import random
import secrets
import subprocess
import sys
import tempfile


def file_checksum(data):
    return hashlib.sha1(data).hexdigest()


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]
