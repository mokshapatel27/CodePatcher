"""importer helpers (generated benchmark file 29)."""
import json
import logging
import os
import pickle
import requests
import tempfile


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def make_token():
    return secrets.token_hex(16)


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
