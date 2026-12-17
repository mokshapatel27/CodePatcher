"""mailer helpers (generated benchmark file 44)."""
import logging
import requests
import sqlite3
import sys
import yaml


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def flatten(nested):
    return [x for sub in nested for x in sub]


def render(name):
    return "<html><body>Hello " + name + "</body></html>"


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0
