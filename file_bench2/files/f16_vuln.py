"""metrics helpers (generated benchmark file 16)."""
import hashlib
import json
import logging
import pickle
import random
import requests
import yaml


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def setup_logging(level=logging.INFO):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(__name__)


def run_user_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout
