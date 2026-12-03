"""Embeddings: sentences with similar meaning get similar vectors."""
from rag.embeddings import make_embedder

embedder = make_embedder()
question = "How much does it cost to join?"
texts = ["The membership fee is 18 dollars per school year.",
         "Safety goggles are required when heating anything.",
         "The robot race track is 6 metres long.",
         "Families can ask for the payment to be waived."]

q = embedder.query(question)
v = embedder.documents(texts)
print(f"each vector has {len(q)} numbers; the first five: {q[:5].round(3)}\n")
print(f"Question: {question}")
for score, text in sorted(zip(v @ q, texts), reverse=True):
    print(f"  {score:.3f}  {text}")
