"""reports helpers (generated benchmark file 43)."""
import json
import logging
import pickle
import requests
import sqlite3
import subprocess
import sys


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def check_admin(user):
    if user.get("role") != "admin":
        raise PermissionError("admin only")
    return True


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def find_user(db, name):
    cur = db.cursor()
    cur.execute("SELECT id, email FROM users WHERE name = ?", (name,))
    return cur.fetchone()


def flatten(nested):
    return [x for sub in nested for x in sub]


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True
