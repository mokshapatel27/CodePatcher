"""inventory helpers (generated benchmark file 30)."""
import hashlib
import json
import logging
import os
import pickle
import random
import secrets


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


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


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def session_id():
    return str(random.random())[2:]


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = '%s'" % name)
    return cur.fetchone()
