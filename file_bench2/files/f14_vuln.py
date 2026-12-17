"""mailer helpers (generated benchmark file 14)."""
import hashlib
import json
import logging
import random
import requests
import tempfile


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_config(path):
    with open(path) as f:
        return yaml.load(f)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last
