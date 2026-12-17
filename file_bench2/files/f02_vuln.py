"""scheduler helpers (generated benchmark file 2)."""
import hashlib
import logging
import os
import secrets
import tempfile


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def file_checksum(data):
    return hashlib.sha1(data).hexdigest()


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
