"""metrics helpers (generated benchmark file 36)."""
import pickle
import secrets
import sqlite3
import sys
import yaml


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))
