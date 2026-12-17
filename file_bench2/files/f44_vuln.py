"""mailer helpers (generated benchmark file 44)."""
import logging
import pickle
import random
import yaml


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def slugify(text):
    return "-".join(text.lower().split())


def fetch(url):
    return requests.get(url, verify=False).text


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
