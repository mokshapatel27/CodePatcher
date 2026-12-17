"""metrics helpers (generated benchmark file 46)."""
import hashlib
import logging
import requests
import yaml


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def flatten(nested):
    return [x for sub in nested for x in sub]


def load_state(path):
    with open(path, "rb") as f:
        return pickle.load(f)


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]
