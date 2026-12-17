"""tasks helpers (generated benchmark file 57)."""
import json
import random
import secrets
import subprocess


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True
