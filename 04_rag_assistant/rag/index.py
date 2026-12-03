"""The searchable index: chunks, their vectors, and three ways to search."""
import json
from pathlib import Path

import numpy as np
from langchain_core.documents import Document

from .chunker import chunk
from .keyword import BM25
from .loaders import load_folder
from .stores import STORES


class Index:
    def __init__(self, chunks, vectors, embedder, store="faiss"):
        self.chunks, self.vectors, self.embedder = chunks, vectors, embedder
        self.store = STORES[store](vectors)
        self.keywords = BM25([c.page_content for c in chunks])

    @classmethod
    def build(cls, folder, embedder, size=500, overlap=80, store="faiss"):
        chunks = chunk(load_folder(folder), size, overlap)
        vectors = embedder.documents([c.page_content for c in chunks])
        return cls(chunks, vectors, embedder, store)

    def search(self, question, k=4, mode="hybrid"):
        """Return a list of (chunk, similarity of meaning)."""
        query = self.embedder.query(question)
        meaning = [i for i, _ in self.store.search(query, 20)]
        if mode == "semantic":
            order = meaning
        elif mode == "keyword":
            order = [i for i, _ in self.keywords.search(question, 20)]
        elif mode == "hybrid":
            order = fuse(meaning, [i for i, _ in self.keywords.search(question, 20)])
        else:
            raise ValueError(f"Unknown search mode {mode!r}")
        return [(self.chunks[i], float(self.vectors[i] @ query)) for i in order[:k]]

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        np.save(folder / "vectors.npy", self.vectors)
        rows = [{"text": c.page_content, "metadata": c.metadata} for c in self.chunks]
        (folder / "chunks.json").write_text(json.dumps(
            {"embedder": self.embedder.name, "chunks": rows}, indent=1))

    @classmethod
    def load(cls, folder, embedder, store="faiss"):
        folder = Path(folder)
        data = json.loads((folder / "chunks.json").read_text())
        if data["embedder"] != embedder.name:
            raise ValueError(f"This index was built with {data['embedder']}, "
                             f"not {embedder.name}. Run ingest.py again.")
        chunks = [Document(page_content=r["text"], metadata=r["metadata"]) for r in data["chunks"]]
        return cls(chunks, np.load(folder / "vectors.npy"), embedder, store)


def fuse(*rankings, k=60):
    """Reciprocal rank fusion: items placed high in any list rise to the top."""
    points = {}
    for ranking in rankings:
        for place, item in enumerate(ranking):
            points[item] = points.get(item, 0.0) + 1.0 / (k + place + 1)
    return sorted(points, key=points.get, reverse=True)
