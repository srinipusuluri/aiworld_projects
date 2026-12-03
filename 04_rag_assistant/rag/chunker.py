"""Cut documents into small, searchable pieces."""
from langchain_core.documents import Document
from langchain_text_splitters import (MarkdownHeaderTextSplitter,
                                      RecursiveCharacterTextSplitter)

HEADINGS = MarkdownHeaderTextSplitter([("#", "title"), ("##", "section")])


def sections(doc):
    """Split markdown at its headings, keeping the headings as labels."""
    if not doc.metadata["source"].endswith(".md"):
        return [doc]
    return [Document(page_content=s.page_content, metadata={**doc.metadata, **s.metadata})
            for s in HEADINGS.split_text(doc.page_content)]


def chunk(docs, size=500, overlap=80):
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
    chunks = splitter.split_documents([s for d in docs for s in sections(d)])
    for number, c in enumerate(chunks):
        c.metadata["id"] = number
        label = " > ".join(c.metadata[k] for k in ("title", "section") if k in c.metadata)
        if label:                       # a chunk should make sense on its own
            c.page_content = f"{label}\n{c.page_content}"
    return chunks
