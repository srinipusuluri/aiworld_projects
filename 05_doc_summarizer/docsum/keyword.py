"""BM25 keyword search (explained in Project 4), to pick the useful pieces."""
import math
import re
from collections import Counter

STOP = set("a an and are as at be by can did do does for from how i if in is it its may "
           "many much of on or the their there to was were what when where which who "
           "why will with".split())


def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in found if w not in STOP]


def best(question, texts, k=3, k1=1.5, b=0.75):
    """The numbers of the k texts that best match the question, best first."""
    docs = [Counter(words(t)) for t in texts]
    average = sum(sum(d.values()) for d in docs) / len(docs)
    df = Counter(w for d in docs for w in d)

    def score(d):
        norm = k1 * (1 - b + b * sum(d.values()) / average)
        return sum(math.log(1 + (len(docs) - df[w] + 0.5) / (df[w] + 0.5))
                   * d[w] * (k1 + 1) / (d[w] + norm)
                   for w in set(words(question)) if d[w])

    return sorted(range(len(docs)), key=lambda i: -score(docs[i]))[:k]
