"""Three ways to find the nearest vectors. All give the same kind of result:
a list of (chunk number, similarity), best first."""
import uuid

import numpy as np


class NumpyStore:
    """From scratch: compare the question with every chunk."""

    def __init__(self, vectors):
        self.vectors = vectors

    def search(self, query, k):
        scores = self.vectors @ query
        best = np.argsort(-scores)[:k]
        return [(int(i), float(scores[i])) for i in best]


class FaissStore:
    """FAISS: a very fast search library from Meta."""

    def __init__(self, vectors):
        import faiss
        self.index = faiss.IndexFlatIP(vectors.shape[1])    # IP = dot product
        self.index.add(vectors)

    def search(self, query, k):
        scores, ids = self.index.search(query[None], k)
        return [(int(i), float(s)) for i, s in zip(ids[0], scores[0]) if i >= 0]


class ChromaStore:
    """Chroma: a vector database that can also save to disk and filter."""

    def __init__(self, vectors, path=None):
        import chromadb
        from chromadb.config import Settings
        quiet = Settings(anonymized_telemetry=False)
        client = (chromadb.PersistentClient(path, settings=quiet) if path
                  else chromadb.EphemeralClient(settings=quiet))
        self.table = client.create_collection(f"chunks-{uuid.uuid4().hex}",
                                              configuration={"hnsw": {"space": "cosine"}})
        self.table.add(ids=[str(i) for i in range(len(vectors))], embeddings=vectors)

    def search(self, query, k):
        found = self.table.query(query_embeddings=[query], n_results=min(k, self.table.count()))
        return [(int(i), 1.0 - d) for i, d in zip(found["ids"][0], found["distances"][0])]


STORES = {"numpy": NumpyStore, "faiss": FaissStore, "chroma": ChromaStore}
