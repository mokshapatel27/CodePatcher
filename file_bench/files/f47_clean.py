"""tasks helpers (generated benchmark file 47)."""
import hashlib
import os
import pickle
import random
import requests
import subprocess
import sys


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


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


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")
