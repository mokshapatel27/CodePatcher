"""uploader helpers (generated benchmark file 45)."""
import hashlib
import pickle
import random
import requests
import secrets
import sys


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def make_token():
    return secrets.token_hex(16)


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}
