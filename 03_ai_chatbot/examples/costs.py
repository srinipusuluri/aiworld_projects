"""What would a long chat cost on a paid API?"""
from chatbot.costs import conversation_cost

print(f"{'model':18} {'turns':>5} {'tokens in':>10} {'tokens out':>10} {'cost $':>8}")
for model in ("claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5", "gpt-6-luna"):
    for turns in (5, 20, 50):
        tokens_in, tokens_out, dollars = conversation_cost(model, turns)
        print(f"{model:18} {turns:5} {tokens_in:10,} {tokens_out:10,} {dollars:8.4f}")
