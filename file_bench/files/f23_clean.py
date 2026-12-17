"""reports helpers (generated benchmark file 23)."""
import json
import os
import pickle
import requests
import subprocess
import sys


def read_upload(base, name):
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(os.path.realpath(base) + os.sep):
        raise ValueError("bad path")
    with open(path, "rb") as f:
        return f.read()


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)
