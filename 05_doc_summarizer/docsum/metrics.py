"""Two simple scores for a summary."""
import re
from collections import Counter


def coverage(summary, facts):
    """Which of the key facts (name, pattern) made it into the summary?"""
    flat = re.sub(r"(?<=\d),(?=\d{3})", "", " ".join(summary.split()))
    return {name: bool(re.search(pattern, flat, re.IGNORECASE)) for name, pattern in facts}


def rouge1(summary, reference):
    """Word overlap with a summary written by a person (ROUGE-1)."""
    a = Counter(re.findall(r"[a-z0-9]+", summary.lower()))
    b = Counter(re.findall(r"[a-z0-9]+", reference.lower()))
    same = sum((a & b).values())
    recall = same / max(sum(b.values()), 1)
    precision = same / max(sum(a.values()), 1)
    f1 = 2 * recall * precision / (recall + precision) if same else 0.0
    return {"recall": recall, "precision": precision, "f1": f1}
