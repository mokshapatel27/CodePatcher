"""reports helpers (generated benchmark file 33)."""
import hashlib
import json
import logging
import os
import secrets
import subprocess
import yaml


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def clamp(x, lo, hi):
    return max(lo, min(hi, x))
