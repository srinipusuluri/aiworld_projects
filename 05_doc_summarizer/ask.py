"""Ask about a file.   python ask.py samples/garden_report.pdf "Who takes over?" """
import argparse
import sys

from docsum import DocQA, load
from docsum.errors import friendly_error
from docsum.llm import PROVIDERS, make_llm


def show(qa, question):
    r = qa.ask(question)
    print(r.answer)
    if r.quote:
        where = f"page {r.page}" if r.page else "NOT FOUND"
        print(f'   quote ({where}): "{r.quote}"')
    for w in r.warnings:
        print("   warning:", w)


def main():
    ap = argparse.ArgumentParser(description="Ask questions about a document.")
    ap.add_argument("file")
    ap.add_argument("question", nargs="*")
    ap.add_argument("--provider", choices=PROVIDERS, default="ollama")
    ap.add_argument("--model")
    ap.add_argument("--mode", choices=["auto", "whole", "search"], default="auto")
    args = ap.parse_args()
    try:
        context = PROVIDERS[args.provider].context
        qa = DocQA(load(args.file), make_llm(args.provider, args.model, context),
                   context, args.mode)
        if args.question:
            show(qa, " ".join(args.question))
            return
        while question := input("\nQuestion (Enter to quit): ").strip():
            show(qa, question)
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception as e:
        sys.exit(friendly_error(e))


if __name__ == "__main__":
    main()
