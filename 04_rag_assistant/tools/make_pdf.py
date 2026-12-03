"""Create the printer manual PDF, so the project can show how PDFs are read."""
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate

PAGES = [
    ("3D Printer Manual", [
        ("Before printing", "Only members who have finished the printer training may start a "
         "print. Check that the bed is clean and empty. The club prints with PLA filament "
         "only; ABS is not permitted because of its fumes."),
        ("Settings", "Use a nozzle temperature of 205 degrees Celsius and a bed temperature "
         "of 60 degrees Celsius. The standard layer height is 0.2 millimetres.")]),
    ("3D Printer Manual, page 2", [
        ("Limits", "A single print may take no longer than 3 hours during club time. Each "
         "member may use up to 100 grams of filament per month without asking."),
        ("Problems", "If the first layer does not stick, clean the bed with alcohol wipes and "
         "run bed levelling. If the filament stops coming out, do not pull it: call an adult.")]),
]

styles = getSampleStyleSheet()
story = []
for title, sections in PAGES:
    story.append(Paragraph(title, styles["Title"]))
    for heading, text in sections:
        story += [Paragraph(heading, styles["Heading2"]), Paragraph(text, styles["BodyText"])]
    story.append(PageBreak())
out = Path(__file__).resolve().parent.parent / "docs_kb" / "printer_manual.pdf"
SimpleDocTemplate(str(out), pagesize=letter, invariant=1).build(story[:-1])
print("wrote", out.name)
