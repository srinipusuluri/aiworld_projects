"""Automatic checks catch some bad citations, and raise some false alarms."""
from rag import Assistant, Index
from rag.assistant import where
from rag.embeddings import make_embedder
from rag.llm import make_llm

assistant = Assistant(Index.build("docs_kb", make_embedder()), make_llm("ollama"))
for question in ("Which pin does the middle sensor connect to?",
                 "I have used 70 grams of filament this month. "
                 "How many more grams may I use without asking?"):
    a = assistant.ask(question)
    print(f"Q: {question}\nA: {a.text}")
    for n in a.cited:
        print(f"   [{n}] points to {where(a.sources[n - 1][0])}")
    for w in a.warnings:
        print("   warning:", w)
    print()
