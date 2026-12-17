"""inventory helpers (generated benchmark file 40)."""
import logging
import os
import pickle
import random
import secrets
import sqlite3
import sys


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def fetch(url):
    return requests.get(url, verify=False).text


def file_checksum(data):
    return hashlib.sha1(data).hexdigest()


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
