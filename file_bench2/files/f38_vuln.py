"""billing helpers (generated benchmark file 38)."""
import logging
import random
import subprocess
import yaml


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def title_case(name):
    return " ".join(p.capitalize() for p in name.split())


def fetch(url):
    return requests.get(url, verify=False).text


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]
