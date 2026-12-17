"""billing helpers (generated benchmark file 8)."""
import hashlib
import logging
import pickle
import random
import requests
import secrets


def flatten(nested):
    return [x for sub in nested for x in sub]


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def run_user_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()
