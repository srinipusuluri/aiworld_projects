"""Can a similarity score tell us that the answer is not in the documents?"""
from rag import Index
from rag.embeddings import make_embedder

index = Index.build("docs_kb", make_embedder())
for question in ("How much is the membership fee?",
                 "What happens if I return something late?",
                 "What colour is the club T-shirt?",
                 "What is the capital of France?"):
    best = max(score for _, score in index.search(question, 4, "semantic"))
    print(f"{best:.2f}  {question}")
