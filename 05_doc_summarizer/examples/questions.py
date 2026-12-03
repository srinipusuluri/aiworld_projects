"""Three kinds of question: stated, missing, and needing arithmetic."""
from ask import show
from docsum import DocQA, load
from docsum.llm import make_llm

qa = DocQA(load("samples/garden_report.pdf"), make_llm("ollama"))
for question in ("Who is taking over as coordinator?",
                 "How many bee hives does the garden keep?",
                 "How much money is left after spending is taken from income?"):
    print("Q:", question)
    show(qa, question)
    print()
