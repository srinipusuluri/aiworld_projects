"""Pull tasks out of meeting minutes as data."""
from docsum import load
from docsum.extract import extract
from docsum.llm import make_llm

doc = load("samples/meeting_minutes.txt")
facts = extract(doc, make_llm("ollama"))
print(f"date: {facts.date}\npresent: {', '.join(facts.present)}")
print(f"money left: {facts.money_left}\n")
print(f"{'who':16}{'due':14}what")
for t in facts.tasks:
    print(f"{t.who[:15]:16}{t.due[:13]:14}{t.what[:60]}")
