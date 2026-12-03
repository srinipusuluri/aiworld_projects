"""A high score does not mean a true summary."""
from docsum import load
from docsum.check import find_quote, unsupported_numbers
from docsum.metrics import rouge1

doc = load("samples/garden_report.pdf")
reference = "Members donated 610 kilograms of produce to the Eastside Food Pantry."
wrong = "Members donated 160 kilograms of produce to the Eastside Food Pantry."
other = "The food bank received a large gift of vegetables from the gardeners."

for name, text in (("wrong number", wrong), ("true, other words", other)):
    print(f"{name:18} ROUGE-1 {rouge1(text, reference)['f1']:.2f}   "
          f"numbers not in document: {unsupported_numbers(text, doc.text) or 'none'}")

print("\nreal quote     -> page", find_quote(
    "This year members donated 610 kilograms of fresh produce", doc.pages))
print("altered quote  -> page", find_quote(
    "This year members donated 160 kilograms of fresh produce", doc.pages))
