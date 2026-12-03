"""A small memory budget makes the bot forget the oldest turns."""
from chatbot import ChatMemory, Chatbot, make_model

for budget in (2000, 120):
    bot = Chatbot(make_model("ollama"), memory=ChatMemory(budget))
    bot.ask("Remember this: the secret club meets on Tuesday.")
    bot.ask("Tell me one fact about elephants.")
    bot.ask("Tell me one fact about oceans.")
    sent = len(bot.memory.window())
    answer = bot.ask("Which day does the secret club meet?").text
    print(f"budget {budget:>4}: sent {sent} old turns -> {answer}")
