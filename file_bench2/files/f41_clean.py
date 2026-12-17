"""notes helpers (generated benchmark file 41)."""
import json
import os
import secrets
import subprocess
import sys
import tempfile


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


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


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)
