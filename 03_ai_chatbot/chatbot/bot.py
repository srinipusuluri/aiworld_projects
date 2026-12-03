"""The chatbot: prompt + memory + model, with streaming."""
import time
from dataclasses import dataclass, field

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from .guards import check_input
from .memory import ChatMemory
from .personas import PERSONAS

PROMPT = ChatPromptTemplate.from_messages([
    ("system", "{system}"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

REFUSED = "I can't help with that request. Try asking in a different way."


@dataclass
class Reply:
    text: str = ""
    seconds: float = 0.0
    first_token: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    stop_reason: str = ""
    warnings: list = field(default_factory=list)


class Chatbot:
    def __init__(self, model, persona="helpful", memory=None):
        self.chain = PROMPT | model
        self.system = PERSONAS.get(persona, persona)   # a name, or your own text
        self.memory = memory if memory is not None else ChatMemory()
        self.last = Reply()

    def stream(self, question):
        """Yield the answer piece by piece. Details end up in self.last."""
        question, warnings = check_input(question)
        reply = self.last = Reply(warnings=warnings)
        inputs = {"system": self.system, "history": self.memory.messages(),
                  "question": question}
        start, whole = time.perf_counter(), None
        for chunk in self.chain.stream(inputs):
            whole = chunk if whole is None else whole + chunk
            piece = str(chunk.text)                    # text only, any provider
            if piece:
                reply.first_token = reply.first_token or time.perf_counter() - start
                reply.text += piece
                yield piece
        reply.seconds = time.perf_counter() - start
        self._finish(question, whole)
        if reply.stop_reason == "refusal":
            reply.text = REFUSED
            yield "\n" + REFUSED
        elif reply.text:
            self.memory.add(question, reply.text)      # remember only good turns

    def _finish(self, question, whole):
        if whole is None:
            return
        usage = whole.usage_metadata or {}
        meta = whole.response_metadata or {}
        self.last.input_tokens = usage.get("input_tokens", 0)
        self.last.output_tokens = usage.get("output_tokens", 0)
        self.last.stop_reason = str(meta.get("stop_reason") or meta.get("done_reason")
                                    or meta.get("finish_reason") or "")

    def ask(self, question):
        for _ in self.stream(question):
            pass
        return self.last
