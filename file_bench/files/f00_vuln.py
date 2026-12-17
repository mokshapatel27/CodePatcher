"""inventory helpers (generated benchmark file 0)."""
import pickle
import random
import requests
import sqlite3
import subprocess
import sys
import tempfile


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def flatten(nested):
    return [x for sub in nested for x in sub]


def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0
