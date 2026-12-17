"""importer helpers (generated benchmark file 39)."""
import json
import logging
import pickle
import secrets
import sys


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]
