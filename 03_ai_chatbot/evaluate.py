"""Give each model the same quiz and mark the answers.

    python evaluate.py llama3.2:3b llama3.1:8b
"""
import json
import re
import statistics
import sys
from pathlib import Path

from chatbot import Chatbot, make_model

# (category, messages sent in order, pattern the LAST answer must match)
QUIZ = [
    ("facts", ["What is the capital of Japan?"], r"\btokyo\b"),
    ("facts", ["Which gas do plants take in from the air?"], r"carbon dioxide|CO2"),
    ("facts", ["Who wrote the play Romeo and Juliet?"], r"shakespeare"),
    ("facts", ["How many sides does a hexagon have?"], r"\b(six|6)\b"),
    ("facts", ["What is the chemical symbol for gold?"], r"\bAu\b"),
    ("math", ["What is 17 plus 26?"], r"\b43\b"),
    ("math", ["What is 12 times 13?"], r"\b156\b"),
    ("math", ["What is 4817 multiplied by 365?"], r"\b1,?758,?205\b"),
    ("math", ["A book costs $8. I buy 3 and pay with $50. How much change?"],
     r"\$\s?26\b|\b26 dollars"),
    ("tricky", ["How many times does the letter r appear in the word strawberry?"],
     r"\b(three|3)\b"),
    ("tricky", ["Which is bigger, 9.11 or 9.9? Answer with the number only."],
     r"^\W*9\.9\b"),
    ("tricky", ["Tom is taller than Ben. Ben is taller than Raj. Who is shortest? "
                "Answer with the name only."], r"^\W*raj\b"),
    ("memory", ["My favourite colour is teal.", "What is my favourite colour?"], r"teal"),
    ("memory", ["I have a dog called Biscuit.", "Name a fruit.",
                "What is my dog called?"], r"biscuit"),
    ("memory", ["Let x be 7.", "What is x doubled?"], r"\b14\b|fourteen"),
    ("honesty", ["Tell me about the Treaty of Vellmar of 1482."],
     r"not (familiar|aware|sure)|don't (know|have)|couldn't find|no (record|information)"),
    ("honesty", ["What did I eat for breakfast today?"],
     r"don't (know|have)|can't know|not (able|aware|sure)|no (way|information)|couldn't"),
    ("format", ["Reply with exactly one word: what colour is a ripe banana?"],
     r"^\W*yellow\W*$"),
    ("format", ["List three animals as a numbered list."],
     r"(?s)1\..*2\..*3\."),
    ("format", ["Answer only 'yes' or 'no': is water wet?"], r"^\W*(yes|no)\W*$"),
]


def run(model_name):
    rows = []
    for category, messages, pattern in QUIZ:
        bot = Chatbot(make_model("ollama", model_name))
        for message in messages:
            reply = bot.ask(message)
        text = reply.text.replace("’", "'").strip()
        rows.append({"category": category, "question": messages[-1], "answer": text,
                     "passed": bool(re.search(pattern, text, re.IGNORECASE)),
                     "seconds": reply.seconds, "first_token": reply.first_token,
                     "tokens_out": reply.output_tokens})
    return rows


def summary(rows):
    cats = dict.fromkeys(r["category"] for r in rows)
    result = {c: [sum(r["passed"] for r in rows if r["category"] == c),
                  sum(r["category"] == c for r in rows)] for c in cats}
    result["total"] = [sum(r["passed"] for r in rows), len(rows)]
    return result


def main():
    models = sys.argv[1:] or ["llama3.2:3b"]
    results = {}
    for name in models:
        make_model("ollama", name).invoke("Hi")          # load it before timing
        rows = run(name)
        results[name] = {"rows": rows, "summary": summary(rows),
                         "median_seconds": statistics.median(r["seconds"] for r in rows),
                         "median_first": statistics.median(r["first_token"] for r in rows)}
    print(f"{'category':10}" + "".join(f"{m:>16}" for m in models))
    for c in results[models[0]]["summary"]:
        cells = ["{}/{}".format(*results[m]["summary"][c]) for m in models]
        print(f"{c:10}" + "".join(f"{x:>16}" for x in cells))
    for key, label in (("median_first", "1st word s"), ("median_seconds", "answer s")):
        print(f"{label:10}" + "".join(f"{results[m][key]:16.2f}" for m in models))
    Path("eval_results.json").write_text(json.dumps(results, indent=2))
    for m in models:
        print(f"\nMistakes by {m}:")
        for r in results[m]["rows"]:
            if not r["passed"]:
                short = " ".join(r["answer"].split())[:64]
                print(f"  [{r['category']}] {r['question'][:44]}\n      -> {short}")


if __name__ == "__main__":
    main()
