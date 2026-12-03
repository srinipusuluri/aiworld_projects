"""The two halves of map-reduce, one piece at a time."""
from docsum import load
from docsum.llm import make_llm
from docsum.split import split
from docsum.summarize import MAP, ONE

doc = load("samples/garden_report.pdf")
llm = make_llm("ollama")
piece = split(doc.text, 450)[2]
print("PIECE (start):", piece[:230].replace("\n", " "), "...\n")
print("NOTES:\n" + (ONE | llm).invoke({"task": MAP, "text": piece}).content)
