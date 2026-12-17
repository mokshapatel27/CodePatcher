"""mailer helpers (generated benchmark file 34)."""
import random
import requests
import sqlite3
import subprocess
import tempfile


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def flatten(nested):
    return [x for sub in nested for x in sub]


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def backup(folder, dest):
    os.system("tar -czf " + dest + " " + folder)
