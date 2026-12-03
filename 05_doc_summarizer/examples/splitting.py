"""Cut the report into pieces of different sizes."""
from docsum import load
from docsum.loaders import estimate_tokens
from docsum.split import group, split

doc = load("samples/garden_report.pdf")
for size in (200, 450, 900):
    pieces = split(doc.text, size)
    print(f"max {size:3} tokens -> {len(pieces):2} pieces, sizes",
          [estimate_tokens(p) for p in pieces])
print("\nregrouped into budgets of 900:",
      [estimate_tokens(g) for g in group(split(doc.text, 200), 900)])
