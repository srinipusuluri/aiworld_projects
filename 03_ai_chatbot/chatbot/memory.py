"""Conversation memory. A model remembers nothing: we resend the history."""
import json
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage


def estimate_tokens(text):
    """Rough rule for English: one token is about four characters."""
    return len(text) // 4 + 4


class ChatMemory:
    def __init__(self, max_tokens=2000):
        self.max_tokens = max_tokens
        self.turns = []                      # list of (question, answer)

    def add(self, question, answer):
        self.turns.append((question, answer))

    def clear(self):
        self.turns = []

    def window(self):
        """The newest whole turns that fit inside the token budget."""
        kept, used = [], 0
        for question, answer in reversed(self.turns):
            used += estimate_tokens(question) + estimate_tokens(answer)
            if used > self.max_tokens:
                break
            kept.append((question, answer))
        return kept[::-1]

    def messages(self):
        out = []
        for question, answer in self.window():
            out += [HumanMessage(question), AIMessage(answer)]
        return out

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {"max_tokens": self.max_tokens, "turns": self.turns}
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False))

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text())
        memory = cls(data["max_tokens"])
        memory.turns = [tuple(t) for t in data["turns"]]
        return memory
