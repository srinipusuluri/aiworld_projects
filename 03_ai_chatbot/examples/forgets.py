"""Without history, the model forgets everything between calls."""
from chatbot import Chatbot, make_model

model = make_model("ollama")

model.invoke("My name is Asha and I love astronomy.")
print("No memory:  ", model.invoke("What is my name and my hobby?").content)

bot = Chatbot(model)
bot.ask("My name is Asha and I love astronomy.")
print("With memory:", bot.ask("What is my name and my hobby?").text)
