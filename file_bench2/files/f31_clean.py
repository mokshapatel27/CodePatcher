"""notes helpers (generated benchmark file 31)."""
import json
import os
import pickle
import subprocess
import yaml


def ping(host):
    return subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, check=True).stdout


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


def retry(times, fn, *args):
    last = None
    for _ in range(times):
        try:
            return fn(*args)
        except Exception as exc:
            last = exc
    raise last


def calc(expr):
    import ast
    return ast.literal_eval(expr)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
