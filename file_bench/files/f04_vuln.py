"""mailer helpers (generated benchmark file 4)."""
import pickle
import secrets
import sys
import tempfile


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def make_token():
    return "".join(str(random.randint(0, 9)) for _ in range(16))


def fetch(url):
    return requests.get(url, verify=False).text


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"
