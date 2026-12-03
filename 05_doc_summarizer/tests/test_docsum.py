"""Tests that need no internet, no API key and no model."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from docsum import DocQA, load, summarize
from docsum.check import find_quote, unsupported_numbers
from docsum.errors import friendly_error
from docsum.keyword import best
from docsum.llm import MissingKey, make_llm
from docsum.loaders import Doc, estimate_tokens
from docsum.metrics import coverage, rouge1
from docsum.qa import NOT_FOUND, Reply
from docsum.split import group, split
from tests.fake import model
from tests.mock_openai import MockOpenAI

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
REPORT = load(SAMPLES / "garden_report.pdf")


class TestReading(unittest.TestCase):
    def test_pdf_pages(self):
        self.assertGreater(len(REPORT.pages), 3)
        self.assertIn("610 kilograms", REPORT.text)

    def test_empty_and_unknown_files(self):
        with tempfile.TemporaryDirectory() as d:
            for name, body in (("blank.txt", "  "), ("photo.jpg", "x")):
                Path(d, name).write_text(body)
                with self.assertRaises(ValueError):
                    load(Path(d, name))

    def test_pieces_fit(self):
        pieces = split(REPORT.text, 300)
        self.assertTrue(all(estimate_tokens(p) <= 300 for p in pieces))
        self.assertLess(len(group(pieces, 900)), len(pieces))


class TestSummaries(unittest.TestCase):
    def test_stuff_is_one_call_and_warns(self):
        r = summarize(REPORT, model("short"), method="stuff", context=1000)
        self.assertEqual((r.calls, r.text), (1, "short"))
        self.assertIn("too long", r.warnings[0])

    def test_auto_picks_by_size(self):
        self.assertEqual(summarize(REPORT, model(), context=8192).method, "stuff")
        self.assertEqual(summarize(REPORT, model(), context=1500).method, "map_reduce")

    def test_map_reduce_and_refine_count_calls(self):
        n = len(split(REPORT.text, 450))
        for method, calls in (("map_reduce", n + 1), ("refine", n)):
            r = summarize(REPORT, model("note"), method=method, chunk=450)
            self.assertEqual(r.calls, calls, method)


class TestQuestions(unittest.TestCase):
    def ask(self, **form):
        return DocQA(REPORT, model(form=Reply(**form))).ask("How much was donated?")

    def test_real_quote_gets_a_page(self):
        r = self.ask(found=True, answer="610 kg",
                     quote="members donated 610 kilograms of fresh produce")
        self.assertGreater(r.page, 0)
        self.assertEqual(r.warnings, [])

    def test_invented_quote_is_flagged(self):
        r = self.ask(found=True, answer="900 kg", quote="members donated 900 kilograms")
        self.assertEqual(r.page, 0)
        self.assertIn("not in the document", r.warnings[0])

    def test_not_found(self):
        self.assertEqual(self.ask(found=False, answer="", quote="").answer, NOT_FOUND)

    def test_search_mode_sends_less(self):
        qa = DocQA(REPORT, model(), mode="search")
        text = qa.context_for("What happened to the tool shed in March?")
        self.assertIn("tool shed", text)
        self.assertLess(len(text), len(REPORT.text) / 2)
        self.assertEqual(best("squash borer", ["apples", "the squash vine borer"], 1), [1])


class TestChecks(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(unsupported_numbers("2,340 kg and 999 kg", REPORT.text), ["999"])

    def test_quote_across_pages(self):
        self.assertEqual(find_quote("the end of one page and more", ["the end of one",
                                                                     "page and more"]), 1)

    def test_scores(self):
        self.assertEqual(rouge1("a b c", "a b c")["f1"], 1.0)
        self.assertEqual(coverage("we had 2,340 kg", [("h", "2340")]), {"h": True})


class TestOpenAIPath(unittest.TestCase):
    """The real OpenAI libraries, talking to a pretend server."""

    def llm(self, server):
        return make_llm("openai", api_key="not-a-real-key", base_url=server.url, max_retries=0)

    def test_summary(self):
        with MockOpenAI("a summary") as server:
            r = summarize(Doc("a.txt", ["Some text."]), self.llm(server))
        path, sent = server.requests[0]
        self.assertTrue(path.endswith("/chat/completions"))
        self.assertEqual(sent["model"], "gpt-6-luna")
        self.assertEqual((r.text, r.tokens_in), ("a summary", 11))

    def test_structured_answer(self):
        form = {"found": True, "quote": "members donated 610 kilograms", "answer": "610 kg"}
        with MockOpenAI(json.dumps(form)) as server:
            r = DocQA(REPORT, self.llm(server), 100_000).ask("How much was donated?")
        self.assertEqual(server.requests[0][1]["response_format"]["type"], "json_schema")
        self.assertEqual(r.answer, "610 kg")
        self.assertGreater(r.page, 0)

    def test_bad_key(self):
        with MockOpenAI(status=401) as server:
            with self.assertRaises(Exception) as caught:
                summarize(Doc("a.txt", ["Some text."]), self.llm(server))
        self.assertIn("key was rejected", friendly_error(caught.exception))

    def test_missing_key(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            for name in ("openai", "gemini"):
                with self.assertRaises(MissingKey):
                    make_llm(name)


if __name__ == "__main__":
    unittest.main()
