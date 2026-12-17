"""importer helpers (generated benchmark file 49)."""
import pickle
import requests
import secrets
import sqlite3


def flatten(nested):
    return [x for sub in nested for x in sub]


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]
