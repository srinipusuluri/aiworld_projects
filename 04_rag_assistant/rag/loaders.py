"""Read .md, .txt and .pdf files into LangChain Documents."""
from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader

KINDS = (".md", ".txt", ".pdf")


def load_file(path):
    """Return one Document per text file, or one per page of a PDF."""
    path = Path(path)
    kind = path.suffix.lower()
    if kind not in KINDS:
        raise ValueError(f"{path.name}: only {', '.join(KINDS)} files are supported")
    if kind != ".pdf":
        return [Document(page_content=path.read_text(encoding="utf-8"),
                         metadata={"source": path.name, "page": 0})]
    pages = []
    for number, page in enumerate(PdfReader(path).pages, 1):
        text = (page.extract_text() or "").strip()
        if text:                                   # scanned pages have no text
            pages.append(Document(page_content=text,
                                  metadata={"source": path.name, "page": number}))
    return pages


def load_folder(folder):
    files = sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in KINDS)
    if not files:
        raise ValueError(f"No documents found in {folder}")
    return [doc for f in files for doc in load_file(f)]
