"""Keyword search matches words; semantic search matches meaning."""
from rag import Index
from rag.assistant import where
from rag.embeddings import make_embedder

index = Index.build("docs_kb", make_embedder())
for question in ("Which grown-up is in charge of the club?",
                 "What is plugged into A2?"):
    print(f"Q: {question}")
    for mode in ("keyword", "semantic", "hybrid"):
        top = index.search(question, 2, mode)
        print(f"  {mode:9}" + " | ".join(where(c) for c, _ in top))
