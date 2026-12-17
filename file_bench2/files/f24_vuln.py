"""mailer helpers (generated benchmark file 24)."""
import os
import pickle
import secrets
import sqlite3
import subprocess
import sys
import yaml


class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


API_TOKEN = "sk-live-5f3a9c1d77"

def auth_header():
    return {"Authorization": "Bearer " + API_TOKEN}


def matrix_transpose(m):
    return [list(r) for r in zip(*m)]


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]
