"""scheduler helpers (generated benchmark file 12)."""
import hashlib
import json
import os
import pickle
import random
import sys
import tempfile


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def slugify(text):
    return "-".join(text.lower().split())


def session_id():
    return str(random.random())[2:]
