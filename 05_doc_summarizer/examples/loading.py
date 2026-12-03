"""Look inside a PDF before sending it anywhere."""
from docsum import load

doc = load("samples/garden_report.pdf")
print(f"{doc.name}: {len(doc.pages)} pages, {len(doc.text.split()):,} words, "
      f"about {doc.tokens:,} tokens\n")
for number, page in enumerate(doc.pages, 1):
    print(f"page {number}: {len(page):5} characters, starts: {page[:48]!r}")
