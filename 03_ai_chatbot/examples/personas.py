"""One question, four system prompts."""
from chatbot import Chatbot, make_model
from chatbot.personas import PERSONAS

for name in PERSONAS:
    bot = Chatbot(make_model("ollama"), name)
    print(f"--- {name} ---")
    print(bot.ask("What is gravity? Be very short.").text, "\n")
