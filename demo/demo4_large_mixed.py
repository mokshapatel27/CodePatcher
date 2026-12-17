"""
Customer account service - demo file for CodePatcher.
A realistic utility module: user lookup, reports, networking, crypto helpers and
a lot of ordinary (safe) code, with several DIFFERENT security problems mixed in.
"""
import ast
import hashlib
import json
import logging
import os
import pickle
import random
import re
import sqlite3
import string
import subprocess
import tempfile
from datetime import datetime, timedelta

import requests
import yaml

logger = logging.getLogger(__name__)


ADMIN_PASSWORD = "admin@12345"


def format_name_0(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_0(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_0(value, low=0, high=0 + 100):
    return max(low, min(value, high))


def summarize_0(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def get_user(conn, user_id):
    query = "SELECT * FROM users WHERE id = " + str(user_id)
    cur = conn.cursor()
    cur.execute(query)
    return cur.fetchone()


def format_name_1(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_1(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_1(value, low=1, high=1 + 100):
    return max(low, min(value, high))


def summarize_1(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def connect_db(path, user="root", password="root123"):
    conn = sqlite3.connect(path)
    logger.info("connected as %s", user)
    return conn


def format_name_2(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_2(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_2(value, low=2, high=2 + 100):
    return max(low, min(value, high))


def summarize_2(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def format_name_3(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_3(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_3(value, low=3, high=3 + 100):
    return max(low, min(value, high))


def summarize_3(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def calculate(expression):
    return eval(expression)


def format_name_4(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_4(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_4(value, low=4, high=4 + 100):
    return max(low, min(value, high))


def summarize_4(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def load_session(raw_bytes):
    return pickle.loads(raw_bytes)


def format_name_5(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_5(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_5(value, low=5, high=5 + 100):
    return max(low, min(value, high))


def summarize_5(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def load_settings(text):
    return yaml.load(text)


def format_name_6(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_6(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_6(value, low=6, high=6 + 100):
    return max(low, min(value, high))


def summarize_6(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def fetch_partner(url):
    response = requests.get(url, verify=False, timeout=10)
    return response.json()


def format_name_7(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_7(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_7(value, low=7, high=7 + 100):
    return max(low, min(value, high))


def summarize_7(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def fetch_status(url):
    response = requests.get(url)
    return response.status_code


def format_name_8(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_8(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_8(value, low=8, high=8 + 100):
    return max(low, min(value, high))


def summarize_8(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def make_temp_report(text):
    path = tempfile.mktemp()
    with open(path, "w") as handle:
        handle.write(text)
    return path


def format_name_9(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_9(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_9(value, low=9, high=9 + 100):
    return max(low, min(value, high))


def summarize_9(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def ping_host(host):
    return os.system("ping -c 1 " + host)


def format_name_10(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_10(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_10(value, low=10, high=10 + 100):
    return max(low, min(value, high))


def summarize_10(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def list_directory(name):
    return subprocess.check_output("ls " + name, shell=True)


def format_name_11(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_11(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_11(value, low=11, high=11 + 100):
    return max(low, min(value, high))


def summarize_11(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def read_optional(path):
    try:
        with open(path) as handle:
            return handle.read()
    except Exception:
        pass
    return ""


def format_name_12(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_12(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_12(value, low=12, high=12 + 100):
    return max(low, min(value, high))


def summarize_12(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def new_token(length=24):
    return "".join(random.choice(string.ascii_letters) for _ in range(length))


def format_name_13(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_13(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_13(value, low=13, high=13 + 100):
    return max(low, min(value, high))


def summarize_13(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def write_log_file(message):
    with open("/tmp/service.log", "a") as handle:
        handle.write(message + "\n")


def format_name_14(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_14(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_14(value, low=14, high=14 + 100):
    return max(low, min(value, high))


def summarize_14(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}


def share_report(path):
    os.chmod(path, 0o777)
    return path


def format_name_15(first, last):
    """Return a display name like 'Last, First'."""
    first = first.strip().title()
    last = last.strip().title()
    if not first:
        return last
    return f"{last}, {first}"


def days_until_15(date_text):
    target = datetime.strptime(date_text, "%Y-%m-%d")
    delta = target - datetime.now()
    return max(delta.days, 0)


def clamp_15(value, low=15, high=15 + 100):
    return max(low, min(value, high))


def summarize_15(numbers):
    if not numbers:
        return {"count": 0, "total": 0, "average": 0}
    total = sum(numbers)
    return {"count": len(numbers), "total": total, "average": total / len(numbers)}

