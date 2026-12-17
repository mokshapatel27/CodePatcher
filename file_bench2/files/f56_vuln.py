"""metrics helpers (generated benchmark file 56)."""
import logging
import os
import pickle
import random
import sqlite3
import subprocess
import yaml


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def restore(blob):
    return pickle.loads(blob)


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0
