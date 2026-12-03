"""The smallest possible chat program."""
from langchain_ollama import ChatOllama

model = ChatOllama(model="llama3.2:3b", temperature=0, seed=7)
reply = model.invoke("Why is the sky blue? Answer in two sentences.")

print(reply.content)
print("Tokens in/out:", reply.usage_metadata["input_tokens"],
      reply.usage_metadata["output_tokens"])
