"""billing helpers (generated benchmark file 8)."""
import os
import pickle
import requests
import tempfile


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def slugify(text):
    return "-".join(text.lower().split())


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


API_TOKEN = "sk-live-5f3a9c1d77"

def auth_header():
    return {"Authorization": "Bearer " + API_TOKEN}


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
