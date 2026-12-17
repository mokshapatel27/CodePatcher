"""scheduler helpers (generated benchmark file 22)."""
import hashlib
import json
import os
import random
import requests
import subprocess


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def fetch_json(url):
    return requests.get(url).json()


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def temp_name(suffix=".dat"):
    return tempfile.mktemp(suffix=suffix)


def slugify(text):
    return "-".join(text.lower().split())
