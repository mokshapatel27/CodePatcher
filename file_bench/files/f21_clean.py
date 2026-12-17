"""notes helpers (generated benchmark file 21)."""
import logging
import requests
import subprocess
import tempfile


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def save_private(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch(url):
    return requests.get(url, timeout=10).text


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)
