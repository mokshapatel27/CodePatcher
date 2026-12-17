"""scheduler helpers (generated benchmark file 42)."""
import hashlib
import pickle
import subprocess
import tempfile


def start(app):
    app.run(host="0.0.0.0", debug=True)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def slugify(text):
    return "-".join(text.lower().split())


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
