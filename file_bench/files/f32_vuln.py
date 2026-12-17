"""scheduler helpers (generated benchmark file 32)."""
import os
import random
import tempfile
import yaml


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


API_TOKEN = "sk-live-5f3a9c1d77"

def auth_header():
    return {"Authorization": "Bearer " + API_TOKEN}


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
