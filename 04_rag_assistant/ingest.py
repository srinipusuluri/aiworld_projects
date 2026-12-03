"""Step 1: read your documents and build the index.   python ingest.py docs_kb"""
import argparse
import sys
import time

from rag import Index
from rag.embeddings import make_embedder
from rag.errors import friendly_error


def main():
    ap = argparse.ArgumentParser(description="Build a searchable index.")
    ap.add_argument("folder", nargs="?", default="docs_kb")
    ap.add_argument("--embedder", choices=["ollama", "openai"], default="ollama")
    ap.add_argument("--size", type=int, default=500, help="characters per chunk")
    ap.add_argument("--overlap", type=int, default=80)
    args = ap.parse_args()
    try:
        start = time.perf_counter()
        index = Index.build(args.folder, make_embedder(args.embedder), args.size, args.overlap)
        index.save("index")
    except Exception as e:
        sys.exit(friendly_error(e))
    sources = {}
    for c in index.chunks:
        sources[c.metadata["source"]] = sources.get(c.metadata["source"], 0) + 1
    for name, count in sources.items():
        print(f"{name:22} {count:3} chunks")
    print(f"{len(index.chunks)} chunks, {index.vectors.shape[1]} numbers each, "
          f"built in {time.perf_counter() - start:.1f}s")


if __name__ == "__main__":
    main()
