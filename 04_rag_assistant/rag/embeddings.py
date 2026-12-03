"""Turn text into vectors (lists of numbers) that capture meaning."""
import numpy as np


class Embedder:
    def __init__(self, model, query_prefix="", document_prefix=""):
        self.model = model
        self.query_prefix, self.document_prefix = query_prefix, document_prefix
        self.name = getattr(model, "model", type(model).__name__)

    def documents(self, texts):
        return unit(self.model.embed_documents([self.document_prefix + t for t in texts]))

    def query(self, text):
        return unit([self.model.embed_query(self.query_prefix + text)])[0]


def unit(vectors):
    """Scale every vector to length 1, so a dot product is cosine similarity."""
    v = np.asarray(vectors, dtype="float32")
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)


def make_embedder(name="ollama", **extra):
    if name == "ollama":
        from langchain_ollama import OllamaEmbeddings
        # This model was trained to see these two labels.
        return Embedder(OllamaEmbeddings(model="nomic-embed-text", **extra),
                        "search_query: ", "search_document: ")
    if name == "openai":
        from langchain_openai import OpenAIEmbeddings
        return Embedder(OpenAIEmbeddings(model="text-embedding-3-small", **extra))
    raise ValueError(f"Unknown embedder {name!r}")
