"""reports helpers (generated benchmark file 3)."""
import hashlib
import json
import requests
import sqlite3
import sys


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)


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


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def flatten(nested):
    return [x for sub in nested for x in sub]


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)
