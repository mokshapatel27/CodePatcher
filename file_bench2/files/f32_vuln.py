"""scheduler helpers (generated benchmark file 32)."""
import hashlib
import secrets
import sqlite3
import subprocess
import sys
import yaml


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def fetch(url):
    return requests.get(url, verify=False).text


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0
