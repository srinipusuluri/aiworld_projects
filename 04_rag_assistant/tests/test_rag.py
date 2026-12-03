"""Tests that need no internet, no API key and no running model."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from langchain_core.language_models import FakeListChatModel

from rag import Assistant, Index
from rag.assistant import UNKNOWN
from rag.chunker import chunk
from rag.embeddings import Embedder, unit
from rag.errors import friendly_error
from rag.index import fuse
from rag.keyword import BM25, words
from rag.llm import MissingKey, make_llm
from rag.loaders import load_file, load_folder
from rag.stores import STORES
from tests.mock_claude import MockClaude

KB = Path(__file__).resolve().parent.parent / "docs_kb"


class FakeEmbeddings:
    """Counts words into 256 buckets. Crude, but fast and repeatable."""

    def embed_query(self, text):
        v = np.zeros(256)
        for w in words(text):
            v[sum(map(ord, w)) % 256] += 1
        return list(v)

    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]


def index(store="numpy"):
    return Index.build(KB, Embedder(FakeEmbeddings()), store=store)


class TestReading(unittest.TestCase):
    def test_loads_text_and_pdf_pages(self):
        pages = load_file(KB / "printer_manual.pdf")
        self.assertEqual([p.metadata["page"] for p in pages], [1, 2])
        self.assertIn("205", pages[0].page_content)
        self.assertGreater(len(load_folder(KB)), 6)

    def test_rejects_other_kinds(self):
        with self.assertRaises(ValueError):
            load_file("photo.jpg")

    def test_chunks_are_small_and_labelled(self):
        chunks = chunk(load_folder(KB), size=300, overlap=40)
        fee = next(c for c in chunks if "18 dollars" in c.page_content)
        self.assertEqual(fee.metadata["section"], "Fees")
        self.assertTrue(fee.page_content.startswith("Greenfield Science Club Handbook > Fees"))
        self.assertTrue(all(len(c.page_content) < 420 for c in chunks))


class TestSearch(unittest.TestCase):
    def test_all_stores_agree(self):
        rng = np.random.default_rng(1)
        vectors = unit(rng.normal(size=(40, 16)))
        results = {n: cls(vectors).search(vectors[7], 3) for n, cls in STORES.items()}
        for name, found in results.items():
            self.assertEqual(found[0][0], 7, name)
            self.assertAlmostEqual(found[0][1], 1.0, places=4)
            self.assertEqual([i for i, _ in found], [i for i, _ in results["numpy"]], name)

    def test_bm25_finds_the_rare_word(self):
        found = BM25(["the cat sat", "the telescope loan", "a dog"]).search("telescope", 2)
        self.assertEqual(found[0][0], 1)

    def test_fusion_rewards_agreement(self):
        self.assertEqual(fuse([1, 2, 3], [3, 2, 9])[0], 3)

    def test_save_and_load(self):
        built = index()
        with tempfile.TemporaryDirectory() as d:
            built.save(d)
            again = Index.load(d, built.embedder, "numpy")
            with self.assertRaises(ValueError):
                Index.load(d, Embedder(object()), "numpy")
        self.assertEqual(len(again.chunks), len(built.chunks))


class TestAssistant(unittest.TestCase):
    def ask(self, reply, question="How much is the membership fee?", **settings):
        return Assistant(index(), FakeListChatModel(responses=[reply]), **settings).ask(question)

    def test_good_answer_passes_checks(self):
        found = index().search("How much is the membership fee?", 4)
        n = next(n for n, (c, _) in enumerate(found, 1) if "18 dollars" in c.page_content)
        a = self.ask(f"The fee is 18 dollars [{n}].")
        self.assertEqual((a.cited, a.warnings), ([n], []))

    def test_wrong_number_is_flagged(self):
        a = self.ask("The fee is 99 dollars [1].")
        self.assertIn("99", " ".join(a.warnings))

    def test_missing_and_false_citations_are_flagged(self):
        self.assertIn("No source", " ".join(self.ask("It is cheap.").warnings))
        self.assertIn("does not exist", " ".join(self.ask("Cheap [9].").warnings))

    def test_low_similarity_skips_the_model(self):
        a = self.ask("should not appear", min_score=2.0)
        self.assertEqual(a.text, UNKNOWN)
        self.assertEqual(a.warnings, [])


class TestClaudePath(unittest.TestCase):
    """The real Claude libraries, talking to a pretend server."""

    def assistant(self, server):
        llm = make_llm("claude", api_key="not-a-real-key", base_url=server.url, max_retries=0)
        return Assistant(index(), llm)

    def test_sources_are_sent(self):
        with MockClaude(text="Tuesday [1].") as server:
            a = self.assistant(server).ask("When does the club meet?")
        sent = server.requests[0]
        self.assertIn("Sources:", str(sent["messages"]))
        self.assertIn("only the numbered sources", str(sent["system"]))
        self.assertNotIn("temperature", sent)
        self.assertEqual(sent["fallbacks"], "default")
        self.assertEqual(a.cited, [1])

    def test_refusal(self):
        with MockClaude(text="partial", stop="refusal") as server:
            a = self.assistant(server).ask("When does the club meet?")
        self.assertTrue(a.refused)

    def test_missing_key_is_explained(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(MissingKey) as caught:
                make_llm("claude")
        self.assertIn("ANTHROPIC_API_KEY", friendly_error(caught.exception))


if __name__ == "__main__":
    unittest.main()
