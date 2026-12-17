"""reports helpers (generated benchmark file 3)."""
import pickle
import random
import subprocess
import sys


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def flatten(nested):
    return [x for sub in nested for x in sub]


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True
