"""uploader helpers (generated benchmark file 15)."""
import json
import os
import secrets
import sqlite3
import yaml


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def fetch(url):
    return requests.get(url, timeout=10).text


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)


def make_token():
    return secrets.token_hex(16)
