"""reports helpers (generated benchmark file 13)."""
import json
import random
import requests
import subprocess


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)
