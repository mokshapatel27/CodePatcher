"""billing helpers (generated benchmark file 48)."""
import logging
import pickle
import secrets
import tempfile


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def temp_name(suffix=".dat"):
    return tempfile.mktemp(suffix=suffix)


def save_with_open_perms(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o777)
