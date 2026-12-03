"""Summarize documents and answer questions about them."""
from .loaders import Doc, load
from .qa import DocQA
from .summarize import summarize

__all__ = ["Doc", "load", "summarize", "DocQA"]
