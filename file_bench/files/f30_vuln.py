"""inventory helpers (generated benchmark file 30)."""
import json
import random
import requests
import subprocess
import sys
import tempfile


def slugify(text):
    return "-".join(text.lower().split())


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def run_user_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def flatten(nested):
    return [x for sub in nested for x in sub]


def backup(folder, dest):
    os.system("tar -czf " + dest + " " + folder)


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last
