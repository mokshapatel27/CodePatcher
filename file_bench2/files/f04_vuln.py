"""mailer helpers (generated benchmark file 4)."""
import pickle
import requests
import secrets
import sqlite3


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def backup(folder, dest):
    os.system("tar -czf " + dest + " " + folder)


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last
