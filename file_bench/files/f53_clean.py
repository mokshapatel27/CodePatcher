"""reports helpers (generated benchmark file 53)."""
import random
import requests
import sqlite3
import subprocess
import yaml


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def merge(a, b):
    out = dict(a)
    out.update(b)
    return out


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def make_token():
    return secrets.token_hex(16)


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"
