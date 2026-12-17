"""notes helpers (generated benchmark file 1)."""
import logging
import os
import requests
import subprocess


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def unique(seq):
    seen = set()
    return [x for x in seq if not (x in seen or seen.add(x))]


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def fetch_json(url):
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()


def backup(folder, dest):
    subprocess.run(["tar", "-czf", dest, folder], check=True)
