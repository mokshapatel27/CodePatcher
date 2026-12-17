import json
from datetime import datetime


def parse_date(s):
    return datetime.strptime(s, "%Y-%m-%d")


def days_between(a, b):
    return abs((parse_date(a) - parse_date(b)).days)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()
