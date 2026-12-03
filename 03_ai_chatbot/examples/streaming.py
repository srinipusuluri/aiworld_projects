"""Show each piece as it arrives, and time it."""
from chatbot import Chatbot, make_model

bot = Chatbot(make_model("ollama"))
for number, piece in enumerate(bot.stream("Count from one to five in words.")):
    if number < 6:
        print(f"piece {number}: {piece!r}")
r = bot.last
print(f"...\nfirst piece after {r.first_token:.2f}s, all done after {r.seconds:.2f}s")
