"""scheduler helpers (generated benchmark file 12)."""
import json
import logging
import pickle
import random
import requests
import sqlite3


def search_items(conn, term):
    return conn.execute(f"SELECT * FROM items WHERE title LIKE '%{term}%'").fetchall()


def slugify(text):
    return "-".join(text.lower().split())


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()
