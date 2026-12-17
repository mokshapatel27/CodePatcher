"""notes helpers (generated benchmark file 1)."""
import json
import logging
import pickle
import secrets
import sqlite3
import subprocess
import sys


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def make_token():
    return secrets.token_hex(16)


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)
