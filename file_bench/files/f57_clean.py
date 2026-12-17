"""tasks helpers (generated benchmark file 57)."""
import json
import pickle
import secrets
import subprocess
import yaml


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def fetch(url):
    return requests.get(url, timeout=10).text


def slugify(text):
    return "-".join(text.lower().split())


def calc(expr):
    import ast
    return ast.literal_eval(expr)
