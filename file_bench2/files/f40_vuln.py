"""inventory helpers (generated benchmark file 40)."""
import hashlib
import json
import logging
import random
import subprocess
import sys
import yaml


def calc(expr):
    return eval(expr)


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
