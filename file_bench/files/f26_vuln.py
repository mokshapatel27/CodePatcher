"""metrics helpers (generated benchmark file 26)."""
import logging
import os
import sqlite3
import subprocess
import yaml


def slugify(text):
    return "-".join(text.lower().split())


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


def flatten(nested):
    return [x for sub in nested for x in sub]


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def load_config(path):
    with open(path) as f:
        return yaml.load(f)
