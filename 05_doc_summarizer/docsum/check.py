"""Checks done by ordinary code, which cannot be talked into agreeing."""
import re


def squash(text):
    """Lower case, plain quotes, one space between words."""
    text = text.lower().replace("’", "'").replace("“", '"').replace("”", '"')
    return " ".join(text.split()).strip(" .\"'")


def find_quote(quote, pages):
    """Page number (from 1) containing the quote, or 0."""
    wanted = squash(quote)
    if len(wanted) < 12:                      # too short to prove anything
        return 0
    for number, page in enumerate(pages, 1):
        if wanted in squash(page):
            return number
    # a sentence may run over from one page to the next
    for number in range(1, len(pages)):
        if wanted in squash(pages[number - 1] + " " + pages[number]):
            return number
    return 0


def numbers(text):
    """Figures of two or more digits, ignoring commas: 2,340 -> 2340."""
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    return set(re.findall(r"\d+(?:\.\d+)?", text)) - set("0123456789")


def unsupported_numbers(summary, source):
    """Numbers that appear in the summary but nowhere in the document."""
    without_list_marks = re.sub(r"(?m)^\s*\d+[.)]\s", "", summary)
    return sorted(numbers(without_list_marks) - numbers(source))
