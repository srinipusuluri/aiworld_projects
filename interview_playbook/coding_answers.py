"""Coding-round answers printed in the playbook. Run this file: every assert must pass."""
import asyncio
import math
import random
import re
import time
from collections import Counter, OrderedDict

import numpy as np


# --- 1
def top_k(matrix, query, k):
    """Cosine top-k: indices and scores, best first."""
    m = matrix / np.maximum(np.linalg.norm(matrix, axis=1, keepdims=True), 1e-12)
    q = query / max(np.linalg.norm(query), 1e-12)
    s = m @ q
    k = min(k, len(s))
    best = np.argpartition(-s, k - 1)[:k]          # O(n), then sort only k
    best = best[np.argsort(-s[best])]
    return best, s[best]


# --- 2
def rrf(*rankings, k=60):
    points = Counter()
    for ranking in rankings:
        for place, item in enumerate(ranking, 1):
            points[item] += 1 / (k + place)
    return [item for item, _ in points.most_common()]


# --- 3
def softmax(z, temperature=1.0):
    z = np.asarray(z, dtype=float) / temperature
    z -= z.max(axis=-1, keepdims=True)             # avoid overflow
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def top_p_sample(logits, p=0.9, temperature=1.0, rng=random):
    probs = softmax(logits, temperature)
    order = np.argsort(-probs)
    cut = int(np.searchsorted(np.cumsum(probs[order]), p)) + 1
    keep = order[:cut]
    return int(rng.choices(list(keep), weights=list(probs[keep]))[0])


# --- 4
def attention(Q, K, V, causal=True):
    scores = Q @ K.T / math.sqrt(K.shape[-1])
    if causal:                                     # no looking at later tokens
        later = np.triu(np.ones(scores.shape, dtype=bool), 1)
        scores = np.where(later, -1e9, scores)
    weights = softmax(scores)
    return weights @ V, weights


# --- 5
def window(turns, budget, count=lambda t: len(t) // 4 + 4):
    """Newest whole (question, answer) turns that fit the token budget."""
    kept, used = [], 0
    for q, a in reversed(turns):
        used += count(q) + count(a)
        if used > budget:
            break
        kept.append((q, a))
    return kept[::-1]


# --- 6
class Retryable(Exception):
    pass


def retry(call, tries=4, base=0.5, sleep=time.sleep, rng=random.random):
    """Exponential backoff with full jitter, only for errors worth retrying."""
    for attempt in range(tries):
        try:
            return call()
        except Retryable:
            if attempt == tries - 1:
                raise
            sleep(rng() * base * 2 ** attempt)


# --- 7
class LRU:
    def __init__(self, size):
        self.size, self.data = size, OrderedDict()

    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.size:
            self.data.popitem(last=False)


# --- 8
async def gather_limited(jobs, limit=3):
    """Run coroutine factories with at most 'limit' at once, keeping order."""
    gate = asyncio.Semaphore(limit)

    async def run(job):
        async with gate:
            return await job()

    return await asyncio.gather(*(run(j) for j in jobs))


# --- 9
def run_agent(model, tools, task, max_steps=5):
    """A minimal tool-calling loop with the safety rails that matter."""
    history = [{"role": "user", "content": task}]
    for _ in range(max_steps):                     # never loop forever
        step = model(history)
        if "answer" in step:
            return step["answer"]
        name, args = step.get("tool"), step.get("args", {})
        if name not in tools:                      # allow-list
            result = f"error: unknown tool {name}"
        else:
            try:
                result = tools[name](**args)
            except Exception as error:             # tell the model, do not crash
                result = f"error: {error}"
        history += [{"role": "assistant", "content": step},
                    {"role": "tool", "content": str(result)}]
    return "stopped: step limit reached"


# --- 10
def precision_recall_ndcg(picks, relevant, n=10):
    gains = [1 if p in relevant else 0 for p in picks[:n]]
    dcg = sum(g / math.log2(i + 2) for i, g in enumerate(gains))
    ideal = sum(1 / math.log2(i + 2) for i in range(min(len(relevant), n)))
    return (sum(gains) / n, sum(gains) / max(len(relevant), 1),
            dcg / ideal if ideal else 0.0)


# --- tests
def tests():
    idx, s = top_k(np.eye(3), np.array([0.0, 2.0, 1.0]), 2)
    assert list(idx) == [1, 2] and s[0] > s[1]
    assert rrf(["a", "b", "c"], ["b", "c", "a"])[0] == "b"
    assert np.isclose(softmax([1000, 1000]).sum(), 1)
    assert top_p_sample([10, 0, 0], p=0.5) == 0
    x = np.random.default_rng(0).normal(size=(4, 8))
    _, w = attention(x, x, x)
    assert np.allclose(w.sum(1), 1) and np.allclose(np.triu(w, 1), 0)
    assert window([("a" * 40, "b"), ("c", "d")], 12) == [("c", "d")]
    calls = []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise Retryable
        return "ok"

    assert retry(flaky, sleep=lambda s: None) == "ok" and len(calls) == 3
    c = LRU(2); c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3)
    assert c.get(2) is None and c.get(1) == 1

    async def job(i):
        await asyncio.sleep(0.01 * (3 - i))
        return i

    assert asyncio.run(gather_limited([lambda i=i: job(i) for i in range(3)], 2)) == [0, 1, 2]
    steps = iter([{"tool": "add", "args": {"a": 2, "b": 3}}, {"tool": "rm"}, {"answer": "5"}])
    assert run_agent(lambda h: next(steps), {"add": lambda a, b: a + b}, "2+3") == "5"
    assert run_agent(lambda h: {"tool": "x"}, {}, "t", 2).startswith("stopped")
    p, r, n = precision_recall_ndcg([1, 2, 3], {1}, 3)
    assert (round(p, 2), r, n) == (0.33, 1.0, 1.0)
    print("all coding answers pass")


if __name__ == "__main__":
    tests()
