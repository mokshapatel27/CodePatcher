"""uploader helpers (generated benchmark file 45)."""
import os
import random
import subprocess
import tempfile


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def make_token():
    return secrets.token_hex(16)


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
