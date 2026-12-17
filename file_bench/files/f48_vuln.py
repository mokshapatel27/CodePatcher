"""billing helpers (generated benchmark file 48)."""
import os
import pickle
import secrets
import subprocess
import tempfile


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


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


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def ping(host):
    return subprocess.check_output("ping -c 1 " + host, shell=True).decode()
