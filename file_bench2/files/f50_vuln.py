"""inventory helpers (generated benchmark file 50)."""
import hashlib
import os
import pickle
import random
import sys


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def read_upload(base, name):
    with open(os.path.join(base, name), "rb") as f:
        return f.read()


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())
