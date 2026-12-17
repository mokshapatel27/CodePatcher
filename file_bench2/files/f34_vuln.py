"""mailer helpers (generated benchmark file 34)."""
import hashlib
import json
import os
import pickle
import sqlite3
import sys
import tempfile


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def calc(expr):
    return eval(expr)


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out
