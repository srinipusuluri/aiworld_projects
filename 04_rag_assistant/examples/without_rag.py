"""The same question with and without the documents."""
from rag import Assistant, Index
from rag.embeddings import make_embedder
from rag.llm import make_llm

llm = make_llm("ollama")
assistant = Assistant(Index.build("docs_kb", make_embedder()), llm)
question = "How much is the Greenfield Science Club membership fee?"

print("WITHOUT documents:\n", llm.invoke(question).content, "\n")
print("WITH documents:\n", assistant.ask(question).text)
