"""billing helpers (generated benchmark file 28)."""
import hashlib
import json
import os
import random
import sqlite3
import subprocess
import sys


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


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


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def temp_name(suffix=".dat"):
    return tempfile.mktemp(suffix=suffix)


def flatten(nested):
    return [x for sub in nested for x in sub]
