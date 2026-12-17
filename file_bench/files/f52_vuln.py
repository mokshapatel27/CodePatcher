"""scheduler helpers (generated benchmark file 52)."""
import os
import requests
import tempfile
import yaml


def file_checksum(data):
    return hashlib.sha1(data).hexdigest()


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


def to_celsius(f):
    return (f - 32) * 5.0 / 9.0


def restore(blob):
    return pickle.loads(blob)
