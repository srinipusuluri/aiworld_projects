"""Three vector stores: same answers, different speed."""
import time

import numpy as np

from rag.embeddings import unit
from rag.stores import STORES

rng = np.random.default_rng(0)
vectors = unit(rng.normal(size=(5_000, 768)))       # random test data
queries = unit(rng.normal(size=(100, 768)))

truth = None
print(f"{'store':8}{'build s':>9}{'search ms':>11}{'same top 5':>12}")
for name, cls in STORES.items():
    start = time.perf_counter()
    store = cls(vectors)
    build = time.perf_counter() - start
    start = time.perf_counter()
    found = [[i for i, _ in store.search(q, 5)] for q in queries]
    each = (time.perf_counter() - start) * 10          # 100 searches -> ms each
    if truth is None:
        truth = found
    same = np.mean([len(set(a) & set(b)) / 5 for a, b in zip(truth, found)])
    print(f"{name:8}{build:9.2f}{each:11.2f}{same:12.0%}")

# The same comparison on our real documents and questions
import json

from rag import Index
from rag.embeddings import make_embedder

index = Index.build("docs_kb", make_embedder(), store="numpy")
asked = [index.embedder.query(q["q"]) for q in json.load(open("questions.json"))]
exact = index.store
for name in ("faiss", "chroma"):
    other = STORES[name](index.vectors)
    same = np.mean([[i for i, _ in other.search(q, 4)] == [i for i, _ in exact.search(q, 4)]
                    for q in asked])
    print(f"real data, {name}: identical top 4 for {same:.0%} of {len(asked)} questions")
