"""Measure summaries and answers on the sample report.

    python evaluate.py llama3.2:3b llama3.1:8b
"""
import json
import re
import statistics
import sys
from pathlib import Path

from docsum import DocQA, load, summarize
from docsum.check import unsupported_numbers
from docsum.llm import make_llm
from docsum.metrics import coverage, rouge1
from docsum.summarize import STYLES

HERE = Path(__file__).resolve().parent
DOC = HERE / "samples" / "garden_report.pdf"
FACTS = json.loads((HERE / "facts.json").read_text())
QUIZ = json.loads((HERE / "questions.json").read_text())

# label, method, context window in tokens
RUNS = [("whole document", "stuff", 8192),
        ("window too small", "stuff", 1280),
        ("map-reduce", "map_reduce", 1280),
        ("refine", "refine", 1280)]


def score_summary(doc, model, method, context):
    llm = make_llm("ollama", model, context)
    r = summarize(doc, llm, "bullets", method, context, chunk=450)
    found = coverage(r.text, FACTS["facts"])
    return {"text": r.text, "words": len(r.text.split()),
            "covered": sum(found.values()), "facts": found,
            "rouge": rouge1(r.text, FACTS["reference"])["f1"],
            "strange": unsupported_numbers(r.text, doc.text + STYLES["bullets"]),
            "calls": r.calls, "tokens_in": r.tokens_in, "seconds": r.seconds}


def score_answers(doc, model, mode):
    qa = DocQA(doc, make_llm("ollama", model, 8192), 8192, mode)
    rows = []
    for item in QUIZ:
        r = qa.ask(item["q"])
        known = "answer" in item
        right = (r.found and bool(re.search(item["answer"], r.answer, re.IGNORECASE))
                 if known else not r.found)
        rows.append({"q": item["q"], "known": known, "right": right, "answer": r.answer,
                     "quote": r.quote, "found": r.found, "page": r.page,
                     "tokens_in": r.tokens_in, "seconds": r.seconds})
    answered = [x for x in rows if x["found"]]
    return {"rows": rows,
            "known": sum(x["right"] for x in rows if x["known"]),
            "unknown": sum(x["right"] for x in rows if not x["known"]),
            "answered": len(answered),
            "quoted": sum(bool(x["page"]) for x in answered),
            "tokens_in": statistics.mean(x["tokens_in"] for x in rows),
            "seconds": statistics.median(x["seconds"] for x in rows)}


def main():
    models = sys.argv[1:] or ["llama3.2:3b"]
    doc = load(DOC)
    n = len(FACTS["facts"])
    total_known = sum("answer" in q for q in QUIZ)
    results = {"tokens": doc.tokens, "summaries": {}, "answers": {}}

    print(f"SUMMARIES of {doc.name} (about {doc.tokens} tokens), {n} key facts")
    for model in models:
        make_llm("ollama", model).invoke("Hi")            # load before timing
        print(f"\n{model}")
        print(f"  {'method':18}{'facts':>7}{'words':>7}{'ROUGE-1':>9}{'odd nums':>10}"
              f"{'calls':>7}{'tokens in':>11}{'seconds':>9}")
        for label, method, context in RUNS:
            s = results["summaries"][f"{model}|{label}"] = score_summary(
                doc, model, method, context)
            print(f"  {label:18}{s['covered']:>4}/{n}{s['words']:7}{s['rouge']:9.2f}{len(s['strange']):10}"
                  f"{s['calls']:7}{s['tokens_in']:11,}{s['seconds']:9.1f}")

    print(f"\nQUESTIONS ({total_known} answerable, {len(QUIZ) - total_known} not)")
    print(f"{'system':24}{'right':>7}{'says no':>9}{'real quotes':>13}{'tokens in':>11}{'seconds':>9}")
    for model in models:
        make_llm("ollama", model).invoke("Hi")
        for mode in ("whole", "search"):
            a = results["answers"][f"{model}|{mode}"] = score_answers(doc, model, mode)
            print(f"{model + ' ' + mode:24}{a['known']:>4}/{total_known}"
                  f"{a['unknown']:>6}/{len(QUIZ) - total_known}"
                  f"{a['quoted']:>10}/{a['answered']:<3}{a['tokens_in']:10.0f}{a['seconds']:9.2f}")
    (HERE / "eval_results.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
