"""reports helpers (generated benchmark file 23)."""
import hashlib
import os
import random
import requests
import subprocess
import sys
import yaml


def slugify(text):
    return "-".join(text.lower().split())


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def flatten(nested):
    return [x for sub in nested for x in sub]


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]
