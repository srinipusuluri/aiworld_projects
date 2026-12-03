"""Summarize a file.   python summarize.py samples/garden_report.pdf"""
import argparse
import sys

from docsum import load, summarize
from docsum.check import unsupported_numbers
from docsum.errors import friendly_error
from docsum.llm import PROVIDERS, make_llm
from docsum.summarize import METHODS, STYLES


def main():
    ap = argparse.ArgumentParser(description="Summarize a document.")
    ap.add_argument("file")
    ap.add_argument("--style", choices=STYLES, default="bullets")
    ap.add_argument("--method", choices=["auto", *METHODS], default="auto")
    ap.add_argument("--provider", choices=PROVIDERS, default="ollama")
    ap.add_argument("--model")
    ap.add_argument("--context", type=int, help="context window in tokens")
    args = ap.parse_args()
    try:
        doc = load(args.file)
        context = args.context or PROVIDERS[args.provider].context
        llm = make_llm(args.provider, args.model, context)
        print(f"{doc.name}: {len(doc.pages)} pages, about {doc.tokens:,} tokens")
        r = summarize(doc, llm, args.style, args.method, context)
    except Exception as e:
        sys.exit(friendly_error(e))
    for w in r.warnings:
        print("WARNING:", w)
    print(f"\n{r.text}\n")
    print(f"[{r.method}: {r.calls} model calls, {r.tokens_in:,} tokens in, "
          f"{r.tokens_out:,} out, {r.seconds:.1f}s]")
    strange = unsupported_numbers(r.text, doc.text + STYLES[args.style])
    if strange:
        print("Check these numbers, they are not in the document:", ", ".join(strange))


if __name__ == "__main__":
    main()
