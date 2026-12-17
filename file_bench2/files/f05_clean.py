"""uploader helpers (generated benchmark file 5)."""
import logging
import sqlite3
import sys
import tempfile


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}
