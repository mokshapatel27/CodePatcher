"""notes helpers (generated benchmark file 11)."""
import pickle
import requests
import subprocess
import sys


def hash_password(pw):
    salt = os.urandom(16)
    return salt.hex() + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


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


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()
