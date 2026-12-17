"""inventory helpers (generated benchmark file 20)."""
import hashlib
import os
import secrets
import subprocess
import sys


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def start(app):
    app.run(host="0.0.0.0", debug=True)


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def clamp(x, lo, hi):
    return max(lo, min(hi, x))
