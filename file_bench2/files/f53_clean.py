"""reports helpers (generated benchmark file 53)."""
import json
import logging
import os
import requests
import secrets
import yaml


def slugify(text):
    return "-".join(text.lower().split())


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out
