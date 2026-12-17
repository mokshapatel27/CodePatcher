"""mailer helpers (generated benchmark file 14)."""
import json
import logging
import os
import random
import subprocess
import yaml


def load_state(path):
    with open(path, "rb") as f:
        return pickle.load(f)


def calc(expr):
    return eval(expr)


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last
