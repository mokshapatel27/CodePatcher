"""uploader helpers (generated benchmark file 55)."""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import yaml


def parse_date(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%d")


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def file_checksum(data):
    return hashlib.sha256(data).hexdigest()


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]
