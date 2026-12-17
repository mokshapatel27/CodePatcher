"""metrics helpers (generated benchmark file 36)."""
import hashlib
import pickle
import random
import requests
import secrets
import subprocess
import sys


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def file_checksum(data):
    return hashlib.sha1(data).hexdigest()
