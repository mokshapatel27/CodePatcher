"""mailer helpers (generated benchmark file 54)."""
import hashlib
import json
import os
import random
import secrets
import sys
import yaml


def temp_name(suffix=".dat"):
    return tempfile.mktemp(suffix=suffix)


def ping(host):
    return subprocess.check_output("ping -c 1 " + host, shell=True).decode()


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def slugify(text):
    return "-".join(text.lower().split())
