"""One article, two audiences."""
from docsum import load, summarize
from docsum.llm import make_llm

doc, llm = load("samples/tides.md"), make_llm("ollama")
for style in ("paragraph", "simple"):
    print(f"--- {style} ---\n{summarize(doc, llm, style).text}\n")
