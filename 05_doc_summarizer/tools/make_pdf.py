"""Turn the invented report into a multi-page PDF, so the project can read pages."""
from pathlib import Path

from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate

here = Path(__file__).resolve().parent
styles = getSampleStyleSheet()
kinds = {"# ": styles["Title"], "## ": styles["Heading2"]}
story = []
for block in (here / "report_text.md").read_text().split("\n"):
    if not block.strip():
        continue
    mark = next((m for m in kinds if block.startswith(m)), "")
    story.append(Paragraph(block[len(mark):], kinds.get(mark, styles["BodyText"])))
out = here.parent / "samples" / "garden_report.pdf"
SimpleDocTemplate(str(out), pagesize=A5, invariant=1).build(story)
print("wrote", out.name)
