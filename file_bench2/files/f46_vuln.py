"""metrics helpers (generated benchmark file 46)."""
import pickle
import requests
import secrets
import yaml


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def word_count(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def run_user_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def start(app):
    app.run(host="0.0.0.0", debug=True)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
