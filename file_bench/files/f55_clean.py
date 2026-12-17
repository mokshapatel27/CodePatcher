"""uploader helpers (generated benchmark file 55)."""
import hashlib
import json
import os
import pickle
import requests
import subprocess


def flatten(nested):
    return [x for sub in nested for x in sub]


def fetch(url):
    return requests.get(url, timeout=10).text


def slugify(text):
    return "-".join(text.lower().split())


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()
