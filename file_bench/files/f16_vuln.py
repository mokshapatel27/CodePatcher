"""metrics helpers (generated benchmark file 16)."""
import json
import os
import subprocess
import sys


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


API_TOKEN = "sk-live-5f3a9c1d77"

def auth_header():
    return {"Authorization": "Bearer " + API_TOKEN}


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)
