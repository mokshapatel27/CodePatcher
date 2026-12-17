"""tasks helpers (generated benchmark file 17)."""
import hashlib
import os
import random
import secrets
import sys


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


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
