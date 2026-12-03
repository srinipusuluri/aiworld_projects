"""Tests that need no internet, no API key and no model."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import anthropic
from langchain_core.language_models import FakeListChatModel

import claude_direct
from chatbot import PROVIDERS, ChatMemory, Chatbot, make_model
from chatbot.bot import REFUSED
from chatbot.costs import conversation_cost, cost
from chatbot.errors import friendly_error
from chatbot.guards import BadInput, check_input
from chatbot.providers import MissingKey
from tests.mock_claude import MockClaude


def fake(*answers):
    return FakeListChatModel(responses=list(answers))


class TestMemory(unittest.TestCase):
    def test_window_keeps_newest_whole_turns(self):
        m = ChatMemory(max_tokens=40)
        for i in range(6):
            m.add(f"question {i}", f"answer {i}")
        self.assertEqual(m.window()[-1], ("question 5", "answer 5"))
        self.assertLess(len(m.window()), 6)
        self.assertEqual(len(m.messages()), 2 * len(m.window()))

    def test_save_and_load(self):
        m = ChatMemory(500)
        m.add("hi", "hello")
        with tempfile.TemporaryDirectory() as d:
            m.save(Path(d) / "chat.json")
            again = ChatMemory.load(Path(d) / "chat.json")
        self.assertEqual(again.turns, [("hi", "hello")])
        self.assertEqual(again.max_tokens, 500)


class TestGuards(unittest.TestCase):
    def test_rejects_empty_and_huge(self):
        for bad in ("   ", "x" * 5000):
            with self.assertRaises(BadInput):
                check_input(bad)

    def test_removes_secrets(self):
        key = "sk-" + "a" * 30                      # a made-up key
        text, warnings = check_input(f"my key is {key}")
        self.assertNotIn(key, text)
        self.assertEqual(len(warnings), 1)


class TestChatbot(unittest.TestCase):
    def test_remembers_the_conversation(self):
        bot = Chatbot(fake("Hi Asha!", "You are Asha."))
        bot.ask("I am Asha")
        self.assertEqual(bot.ask("Who am I?").text, "You are Asha.")
        self.assertEqual(len(bot.memory.turns), 2)

    def test_stream_gives_pieces(self):
        pieces = list(Chatbot(fake("hello")).stream("hi"))
        self.assertGreater(len(pieces), 1)
        self.assertEqual("".join(pieces), "hello")

    def test_failed_turn_is_not_remembered(self):
        bot = Chatbot(fake("x"))
        with self.assertRaises(BadInput):
            bot.ask("")
        self.assertEqual(bot.memory.turns, [])


class TestProviders(unittest.TestCase):
    def test_missing_key_is_explained(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(MissingKey) as caught:
                make_model("claude")
        self.assertIn("ANTHROPIC_API_KEY", friendly_error(caught.exception))

    def test_every_provider_builds(self):
        for name in PROVIDERS:
            extra = {} if name == "ollama" else {"api_key": "not-a-real-key"}
            self.assertTrue(hasattr(make_model(name, **extra), "stream"))


class TestClaudePath(unittest.TestCase):
    """Runs the real Claude libraries against the pretend server."""

    def bot(self, server):
        return Chatbot(make_model("claude", api_key="not-a-real-key",
                                  base_url=server.url, max_retries=0))

    def test_request_and_answer(self):
        with MockClaude() as server:
            reply = self.bot(server).ask("Hello?")
        sent = server.requests[0]
        self.assertEqual(sent["model"], "claude-opus-5-5")
        self.assertEqual(sent["fallbacks"], "default")
        self.assertEqual(sent["output_config"], {"effort": "low"})
        self.assertNotIn("temperature", sent)
        self.assertIn("pretend server", reply.text)
        self.assertEqual(reply.stop_reason, "end_turn")

    def test_refusal(self):
        with MockClaude(text="partial", stop="refusal") as server:
            bot = self.bot(server)
            reply = bot.ask("something")
        self.assertEqual(reply.text, REFUSED)
        self.assertEqual(bot.memory.turns, [])

    def test_bad_key(self):
        with MockClaude(status=401) as server:
            with self.assertRaises(Exception) as caught:
                self.bot(server).ask("Hello?")
        self.assertIn("key was rejected", friendly_error(caught.exception))

    def test_direct_sdk(self):
        with MockClaude() as server:
            client = anthropic.Anthropic(api_key="not-a-real-key", base_url=server.url)
            answer = claude_direct.reply(client, [{"role": "user", "content": "Hi"}],
                                         show=lambda *a, **k: None)
        self.assertIn("pretend server", answer)
        self.assertEqual(server.requests[0]["fallbacks"], "default")


class TestCosts(unittest.TestCase):
    def test_price(self):
        self.assertAlmostEqual(cost("claude-opus-5-5", 1_000_000, 1_000_000), 24.0)

    def test_history_costs_more(self):
        with_memory = conversation_cost("claude-opus-5-5", 20)[2]
        without = conversation_cost("claude-opus-5-5", 20, keep_history=False)[2]
        self.assertGreater(with_memory, without)


if __name__ == "__main__":
    unittest.main()
