"""billing helpers (generated benchmark file 58)."""
import logging
import requests
import secrets
import sys
import yaml


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


DB_PASSWORD = "admin123"

def connect():
    return sqlite3.connect("app.db", timeout=5)


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())
