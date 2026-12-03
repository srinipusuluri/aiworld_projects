"""BM25, the classic keyword search, written from scratch."""
import math
import re
from collections import Counter

STOP = set("a an and are as at be by can do does for from how i if in is it may me my of "
           "on or the their there to what when where which who will with you".split())


def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in found if w not in STOP]


class BM25:
    def __init__(self, texts, k1=1.5, b=0.75):
        self.docs = [Counter(words(t)) for t in texts]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.average = sum(self.lengths) / len(self.docs)
        self.df = Counter(w for d in self.docs for w in d)
        self.k1, self.b = k1, b

    def score(self, query, i):
        total, n = 0.0, len(self.docs)
        for w in set(words(query)):
            tf = self.docs[i][w]
            if tf:
                rarity = math.log(1 + (n - self.df[w] + 0.5) / (self.df[w] + 0.5))
                norm = self.k1 * (1 - self.b + self.b * self.lengths[i] / self.average)
                total += rarity * tf * (self.k1 + 1) / (tf + norm)
        return total

    def search(self, query, k):
        scored = [(i, self.score(query, i)) for i in range(len(self.docs))]
        return sorted((s for s in scored if s[1] > 0), key=lambda s: -s[1])[:k]
