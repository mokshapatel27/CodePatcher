"""reports helpers (generated benchmark file 33)."""
import logging
import os
import secrets
import sys
import tempfile


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def make_token():
    return secrets.token_hex(16)


def flatten(nested):
    return [x for sub in nested for x in sub]
