"""Step 2: ask questions.   python ask.py "When does the club meet?" """
import argparse
import sys

from rag import Assistant, Index
from rag.assistant import where
from rag.embeddings import make_embedder
from rag.errors import friendly_error
from rag.llm import DEFAULTS, make_llm


def show(assistant, question):
    for piece in assistant.stream(question):
        print(piece, end="", flush=True)
    a = assistant.last
    print()
    for n in a.cited:
        chunk, score = a.sources[n - 1]
        print(f"   [{n}] {where(chunk)}  (similarity {score:.2f})")
    for w in a.warnings:
        print("   warning:", w)


def main():
    ap = argparse.ArgumentParser(description="Ask your documents.")
    ap.add_argument("question", nargs="*")
    ap.add_argument("--provider", choices=DEFAULTS, default="ollama")
    ap.add_argument("--model")
    ap.add_argument("--embedder", choices=["ollama", "openai"], default="ollama")
    ap.add_argument("--store", choices=["faiss", "chroma", "numpy"], default="faiss")
    ap.add_argument("-k", type=int, default=4, help="chunks to retrieve")
    args = ap.parse_args()
    try:
        index = Index.load("index", make_embedder(args.embedder), args.store)
        assistant = Assistant(index, make_llm(args.provider, args.model), args.k)
        if args.question:
            show(assistant, " ".join(args.question))
            return
        while question := input("\nQuestion (Enter to quit): ").strip():
            show(assistant, question)
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception as e:
        sys.exit(friendly_error(e))


if __name__ == "__main__":
    main()
