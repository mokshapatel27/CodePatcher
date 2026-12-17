"""inventory helpers (generated benchmark file 10)."""
import json
import logging
import subprocess
import tempfile


def read_env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def load_state(path):
    with open(path, "rb") as f:
        return pickle.load(f)


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run_user_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout
