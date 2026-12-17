"""
fast_analysis.py - speed layer for /analyze on large files.

Why the old path was slow / weak on big files:
  * The whole file was fed to the transformer as ONE input, truncated to the first
    512 tokens. Everything after that was never looked at.
  * Every request re-processed the entire file, even if only one line changed.
  * Short snippets were padded to 512 tokens anyway.
  * Bandit and the model ran one after the other.

What this module does:
  1. chunk_code(): split the file into function/class-sized chunks (via ast).
     Falls back to line windows if the file does not parse (common while typing).
  2. ChunkScorer: scores all chunks in batches (dynamic padding, fp16 on GPU) and
     caches each chunk's probability by content hash, so an edit to one function
     only re-scores that function.
File-level probability = max over chunks (one vulnerable function makes the file
vulnerable), which matches the project's "favor caution" rule.
"""

import ast
import hashlib
import threading
from collections import OrderedDict
from dataclasses import dataclass

import torch


@dataclass
class Chunk:
    start_line: int  # 1-based, inclusive
    end_line: int    # 1-based, inclusive
    text: str


def _top_level_ranges(code: str, n_lines: int):
    """Contiguous (start, end) line ranges, one per top-level statement.
    Returns None if the code does not parse."""
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, RecursionError):
        return None
    if not tree.body:
        return [(1, n_lines)] if n_lines else []

    ranges = []
    prev_end = 0
    for node in tree.body:
        end = getattr(node, "end_lineno", node.lineno)
        ranges.append((prev_end + 1, end))  # includes comments/blank lines before the node
        prev_end = end
    if prev_end < n_lines:  # trailing comments/blank lines
        last_s, _ = ranges[-1]
        ranges[-1] = (last_s, n_lines)
    return ranges


def _windows(start: int, end: int, counts, budget: int, overlap: int):
    """Split [start, end] into line windows of <= budget tokens, with a small overlap."""
    out = []
    i = start
    while i <= end:
        j, total = i, 0
        while j <= end and (j == i or total + counts[j - 1] <= budget):
            total += counts[j - 1]
            j += 1
        out.append((i, j - 1))
        if j - 1 >= end:
            break
        i = max(i + 1, j - overlap)
    return out


def chunk_code(code: str, count_tokens, budget: int = 480, overlap: int = 3):
    """Split source into chunks that each fit in `budget` tokens.

    count_tokens: callable(list[str]) -> list[int], tokens per string.
    """
    lines = code.splitlines()
    n = len(lines)
    if n == 0 or not code.strip():
        return []

    counts = count_tokens(lines)  # one batched call for the whole file
    ranges = _top_level_ranges(code, n)

    spans = []
    if ranges is None:  # syntax error -> plain line windows
        spans = _windows(1, n, counts, budget, overlap)
    else:
        cur_s = cur_e = None
        cur_tok = 0
        for s, e in ranges:
            tok = sum(counts[s - 1:e])
            if tok > budget:  # one huge function/class: flush, then window it
                if cur_s is not None:
                    spans.append((cur_s, cur_e))
                    cur_s = None
                    cur_tok = 0
                spans.extend(_windows(s, e, counts, budget, overlap))
            elif cur_s is not None and cur_tok + tok <= budget:
                cur_e = e
                cur_tok += tok
            else:
                if cur_s is not None:
                    spans.append((cur_s, cur_e))
                cur_s, cur_e, cur_tok = s, e, tok
        if cur_s is not None:
            spans.append((cur_s, cur_e))

    chunks = []
    for s, e in spans:
        text = "\n".join(lines[s - 1:e])
        if text.strip():
            chunks.append(Chunk(s, e, text))
    return chunks


class ChunkScorer:
    """Batched, cached transformer scoring of code chunks."""

    def __init__(self, tokenizer, model, device, max_length=512, batch_size=16, cache_size=4096):
        self.tokenizer = tokenizer
        self.model = model
        self.device = device
        self.max_length = max_length
        self.batch_size = batch_size
        self.cache_size = cache_size
        self._cache = OrderedDict()
        self._cache_lock = threading.Lock()
        self._gpu_lock = threading.Lock()  # one forward pass at a time -> no GPU memory spikes

    def count_tokens(self, texts):
        ids = self.tokenizer(texts, add_special_tokens=False, truncation=False)["input_ids"]
        return [len(x) for x in ids]

    @staticmethod
    def _key(text: str) -> str:
        return hashlib.sha1(text.encode("utf-8")).hexdigest()

    def score(self, texts):
        """Return (list of P(vulnerable) aligned with texts, number of cache hits)."""
        n = len(texts)
        keys = [self._key(t) for t in texts]
        probs = [None] * n
        hits = 0

        with self._cache_lock:
            for i, k in enumerate(keys):
                if k in self._cache:
                    self._cache.move_to_end(k)
                    probs[i] = self._cache[k]
                    hits += 1

        # unique, still-unscored texts, shortest first (less padding per batch)
        todo = {}
        for i, k in enumerate(keys):
            if probs[i] is None and k not in todo:
                todo[k] = texts[i]
        order = sorted(todo.items(), key=lambda kv: len(kv[1]))

        fresh = {}
        if order:
            with self._gpu_lock:
                for b in range(0, len(order), self.batch_size):
                    batch = order[b:b + self.batch_size]
                    enc = self.tokenizer(
                        [t for _, t in batch],
                        truncation=True,
                        padding=True,  # pad to longest in the batch, not always 512
                        max_length=self.max_length,
                        return_tensors="pt",
                    ).to(self.device)
                    with torch.inference_mode(), torch.autocast(
                        device_type=self.device.type, enabled=self.device.type == "cuda"
                    ):
                        logits = self.model(**enc).logits
                    p = torch.softmax(logits.float(), dim=-1)[:, 1].cpu().tolist()
                    for (k, _), pv in zip(batch, p):
                        fresh[k] = pv

            with self._cache_lock:
                for k, pv in fresh.items():
                    self._cache[k] = pv
                while len(self._cache) > self.cache_size:
                    self._cache.popitem(last=False)

        for i, k in enumerate(keys):
            if probs[i] is None:
                probs[i] = fresh[k]
        return probs, hits
