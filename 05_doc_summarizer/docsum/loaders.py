"""Read .pdf, .txt and .md files, keeping track of pages."""
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

KINDS = (".pdf", ".txt", ".md")


@dataclass
class Doc:
    name: str
    pages: list                      # the text of each page

    @property
    def text(self):
        return "\n\n".join(self.pages)

    @property
    def tokens(self):
        return estimate_tokens(self.text)


def estimate_tokens(text):
    """Rough rule for English: one token is about four characters."""
    return len(text) // 4 + 1


def load(path):
    path = Path(path)
    kind = path.suffix.lower()
    if kind not in KINDS:
        raise ValueError(f"{path.name}: only {', '.join(KINDS)} files are supported")
    if kind == ".pdf":
        pages = [(p.extract_text() or "").strip() for p in PdfReader(path).pages]
    else:
        pages = [path.read_text(encoding="utf-8").strip()]
    if not any(pages):
        raise ValueError(f"{path.name} has no readable text. Is it a scanned picture?")
    return Doc(path.name, pages)
