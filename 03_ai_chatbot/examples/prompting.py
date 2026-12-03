"""Does a better prompt fix the mistakes? Test it, do not guess."""
from chatbot import make_model

tests = {
    "strawberry": (
        "How many times does the letter r appear in the word strawberry?",
        "Spell the word strawberry one letter per line, writing 'yes' next to "
        "each letter r. Then count the lines marked yes."),
    "9.11 or 9.9": (
        "Which is bigger, 9.11 or 9.9?",
        "Write 9.11 and 9.9 with two decimal places each, compare them, then "
        "say which is bigger."),
}
model = make_model("ollama")
for name, (plain, better) in tests.items():
    for label, prompt in (("plain", plain), ("better", better)):
        print(f"--- {name}, {label} prompt ---")
        print(model.invoke(prompt).content.strip(), "\n")
