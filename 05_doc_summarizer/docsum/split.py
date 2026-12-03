"""Cut a long document into pieces that fit in a model's context window."""
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .loaders import estimate_tokens


def split(text, max_tokens=600, overlap=40):
    """Prefer to cut between paragraphs, then lines, then sentences."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=max_tokens, chunk_overlap=overlap, length_function=estimate_tokens,
        separators=["\n\n", "\n", ". ", " ", ""], keep_separator="end")
    return splitter.split_text(text)


def group(texts, max_tokens):
    """Pack neighbouring texts together while they fit in the budget."""
    groups, size = [[]], 0
    for t in texts:
        n = estimate_tokens(t)
        if groups[-1] and size + n > max_tokens:
            groups.append([])
            size = 0
        groups[-1].append(t)
        size += n
    return ["\n\n".join(g) for g in groups if g]
