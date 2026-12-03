"""Checks that run on the user's text before it is sent to any model."""
import re

MAX_CHARS = 4000

SECRET_PATTERNS = {
    "API key": r"\b(?:sk-[A-Za-z0-9_-]{16,}|AIza[A-Za-z0-9_-]{30,}|ghp_[A-Za-z0-9]{20,})",
    "card number": r"\b(?:\d[ -]?){15}\d\b",
    "email address": r"\b[\w.+-]+@[\w-]+\.[\w.]+\b",
}


class BadInput(ValueError):
    pass


def check_input(text):
    """Return (safe_text, warnings). Raise BadInput if we should not send it."""
    text = text.strip()
    if not text:
        raise BadInput("Please type a question.")
    if len(text) > MAX_CHARS:
        raise BadInput(f"That is {len(text):,} characters. The limit is {MAX_CHARS:,}.")
    warnings = []
    for kind, pattern in SECRET_PATTERNS.items():
        text, count = re.subn(pattern, f"[{kind} removed]", text)
        if count:
            warnings.append(f"Removed an {kind} before sending." if kind[0] in "Ae"
                            else f"Removed a {kind} before sending.")
    return text, warnings
