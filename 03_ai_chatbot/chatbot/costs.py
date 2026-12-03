"""Estimate what a conversation costs on a paid API.

Prices are US dollars per million tokens (input, output), as listed in
December 2026. Check the provider's price page before relying on them.
"""
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),       # prompts up to 100K tokens
    "gpt-6.2-sol": (2.00, 10.00),
    "gpt-6-luna": (0.10, 0.50),
}


def cost(model, input_tokens, output_tokens):
    price_in, price_out = PRICES[model]
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


def conversation_cost(model, turns, question_tokens=40, answer_tokens=150,
                      system_tokens=50, keep_history=True):
    """Every turn resends the history, so input grows as you chat."""
    history, total_in, total_out = 0, 0, 0
    for _ in range(turns):
        total_in += system_tokens + history + question_tokens
        total_out += answer_tokens
        if keep_history:
            history += question_tokens + answer_tokens
    return total_in, total_out, cost(model, total_in, total_out)
