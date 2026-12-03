"""Measure the system.   python evaluate.py llama3.2:3b llama3.1:8b

Part 1 tests search alone. Part 2 tests the written answers.
"""
import json
import re
import statistics
import sys
from pathlib import Path

from rag import Assistant, Index
from rag.embeddings import make_embedder
from rag.llm import make_llm

QUIZ = json.loads(Path(__file__).with_name("questions.json").read_text())
KNOWN = [q for q in QUIZ if "evidence" in q]      # answerable from the documents
HARD = [q for q in KNOWN if q.get("hard")]         # need a step of reasoning
UNKNOWABLE = [q for q in QUIZ if "evidence" not in q]


def has(chunk, pattern):
    """Search a chunk, ignoring where its lines happen to break."""
    return bool(re.search(pattern, " ".join(chunk.page_content.split())))


def retrieval(index, mode):
    """How often is the needed text found, and how high up?"""
    places = []
    for item in KNOWN:
        found = index.search(item["q"], 10, mode)
        places.append(next((n for n, (c, _) in enumerate(found, 1)
                            if has(c, item["evidence"])), 0))
    n = len(places)
    return {"hit1": sum(p == 1 for p in places) / n,
            "hit4": sum(0 < p <= 4 for p in places) / n,
            "mrr": sum(1 / p for p in places if p) / n, "places": places}


def mark(item, text):
    text = text.replace("’", "'")
    said_unknown = "don't know" in text.lower()
    if "evidence" not in item:
        return said_unknown
    return not said_unknown and bool(re.search(item["answer"], text, re.IGNORECASE))


def answers(ask):
    rows = []
    for item in QUIZ:
        text, extra = ask(item["q"])
        rows.append({"q": item["q"], "known": "evidence" in item,
                     "hard": item.get("hard", False), "answer": text,
                     "passed": mark(item, text), **extra})
    return {"rows": rows,
            "lookup": sum(r["passed"] for r in rows if r["known"] and not r["hard"]),
            "hard": sum(r["passed"] for r in rows if r["hard"]),
            "unknowable": sum(r["passed"] for r in rows if not r["known"]),
            "seconds": statistics.median(r["seconds"] for r in rows)}


def with_rag(index, model):
    assistant = Assistant(index, make_llm("ollama", model))

    def ask(question):
        a = assistant.ask(question)
        evidence = next(q.get("evidence") for q in QUIZ if q["q"] == question)
        good = bool(evidence) and any(has(a.sources[n - 1][0], evidence) for n in a.cited)
        return a.text, {"seconds": a.seconds, "cited": a.cited,
                        "good_citation": good, "warnings": a.warnings}
    return ask


def without_rag(model):
    import time
    llm = make_llm("ollama", model)

    def ask(question):
        start = time.perf_counter()
        text = llm.invoke("Answer in one sentence. If you do not know, say \"I don't "
                          f"know\".\nQuestion about the Greenfield Science Club: {question}").content
        return text, {"seconds": time.perf_counter() - start}
    return ask


def main():
    models = sys.argv[1:] or ["llama3.2:3b"]
    embedder = make_embedder("ollama")
    index = Index.build("docs_kb", embedder)
    results = {"retrieval": {}, "sizes": {}, "answers": {}}

    print(f"SEARCH ({len(KNOWN)} answerable questions, {len(index.chunks)} chunks)")
    print(f"{'method':10}{'first':>8}{'in top 4':>10}{'MRR':>7}")
    for mode in ("keyword", "semantic", "hybrid"):
        r = results["retrieval"][mode] = retrieval(index, mode)
        print(f"{mode:10}{r['hit1']:8.0%}{r['hit4']:10.0%}{r['mrr']:7.2f}")

    print(f"\nCHUNK SIZE (hybrid search)\n{'size':>6}{'chunks':>8}{'first':>8}{'in top 4':>10}"
          f"{'characters sent':>17}")
    for size in (100, 200, 500, 1500):
        other = Index.build("docs_kb", embedder, size, size // 6)
        r = retrieval(other, "hybrid")
        sent = statistics.mean(sum(len(c.page_content) for c, _ in other.search(q["q"], 4))
                               for q in KNOWN)
        results["sizes"][size] = {**r, "chunks": len(other.chunks), "sent": sent}
        print(f"{size:6}{len(other.chunks):8}{r['hit1']:8.0%}{r['hit4']:10.0%}{sent:17.0f}")

    print(f"\nANSWERS\n{'system':24}{'look-up':>8}{'reasoning':>11}"
          f"{'admits unknown':>16}{'median s':>10}")
    for model in models:
        make_llm("ollama", model).invoke("Hi")          # load it before timing
        for label, ask in ((f"{model} alone", without_rag(model)),
                           (f"{model} + RAG", with_rag(index, model))):
            r = results["answers"][label] = answers(ask)
            print(f"{label:24}{r['lookup']:>5}/{len(KNOWN) - len(HARD)}"
                  f"{r['hard']:>9}/{len(HARD)}{r['unknowable']:>13}/"
                  f"{len(UNKNOWABLE)}{r['seconds']:10.2f}")

    print("\nCITATIONS (answerable questions)")
    for model in models:
        rows = [r for r in results["answers"][f"{model} + RAG"]["rows"] if r["known"]]
        good = sum(r["good_citation"] for r in rows)
        flagged = sum(bool(r["warnings"]) for r in rows)
        print(f"{model:24}cites the right source {good}/{len(rows)}, "
              f"warnings on {flagged}")

    results["scores"] = [{"known": "evidence" in q, "best": max(s for _, s in
                          index.search(q["q"], 4, "semantic"))} for q in QUIZ]
    Path("eval_results.json").write_text(json.dumps(results, indent=1))
    label = f"{models[0]} + RAG"
    print(f"\nMistakes by {label}:")
    for r in results["answers"][label]["rows"]:
        if not r["passed"]:
            print(f"  {r['q']}\n     -> {' '.join(r['answer'].split())[:90]}")


if __name__ == "__main__":
    main()
