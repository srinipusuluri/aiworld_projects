"""A conversation is just a list of messages with roles."""
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from chatbot import make_model

messages = [
    SystemMessage("You are a helpful assistant. Answer in one sentence."),
    HumanMessage("Name a planet with rings."),
    AIMessage("Saturn is famous for its rings."),
    HumanMessage("How many moons does it have?"),   # "it" needs the history
]
print(make_model("ollama").invoke(messages).content)
