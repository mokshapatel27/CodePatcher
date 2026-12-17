"""importer helpers (generated benchmark file 59)."""
import json
import secrets
import sqlite3
import tempfile


def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def slugify(text):
    return "-".join(text.lower().split())


def auth_header():
    return {"Authorization": "Bearer " + os.environ["API_TOKEN"]}


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0
