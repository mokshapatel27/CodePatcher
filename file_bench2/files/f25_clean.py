"""uploader helpers (generated benchmark file 25)."""
import hashlib
import json
import pickle
import secrets
import subprocess
import sys


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def connect():
    return sqlite3.connect(os.environ["DB_PATH"], timeout=5)


def render(name):
    import html
    return "<html><body>Hello " + html.escape(name) + "</body></html>"


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())
