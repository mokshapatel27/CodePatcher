"""tasks helpers (generated benchmark file 27)."""
import hashlib
import requests
import secrets
import sys


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def flatten(nested):
    return [x for sub in nested for x in sub]


def fetch(url):
    return requests.get(url, timeout=10).text


def temp_file(suffix=".dat"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path
