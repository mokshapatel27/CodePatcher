"""mailer helpers (generated benchmark file 24)."""
import json
import logging
import pickle
import secrets
import sqlite3
import subprocess


def flatten(nested):
    return [x for sub in nested for x in sub]


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def slugify(text):
    return "-".join(text.lower().split())


class Counter:
    def __init__(self):
        self.counts = {}

    def add(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def top(self, n=3):
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)[:n]


def fetch(url):
    return requests.get(url, verify=False).text
