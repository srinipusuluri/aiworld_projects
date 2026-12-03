"""Confident, fluent, and sometimes wrong."""
from chatbot import Chatbot, make_model

questions = [
    "Tell me about the Treaty of Vellmar of 1482.",        # we made this up
    "How many times does the letter r appear in the word strawberry?",  # 3
    "What is 4817 multiplied by 365?",                     # 1,758,205
]
for question in questions:
    bot = Chatbot(make_model("ollama"), "careful")
    print(f"Q: {question}\nA: {bot.ask(question).text}\n")
