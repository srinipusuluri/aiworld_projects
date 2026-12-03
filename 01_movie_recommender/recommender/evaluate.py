"""Measure how good the top-10 lists are on ratings the model never saw."""
import numpy as np

from .collaborative import LIKE
from .data import profile
from .hybrid import top_n


def ranking_report(model, known, hidden, n_items, n=10):
    """known: history the model may use. hidden: what the user did next."""
    precision, recall, hit, ndcg, shown = [], [], [], [], set()
    liked = hidden[hidden.rating >= LIKE].groupby("u").i.apply(set)
    discount = 1 / np.log2(np.arange(2, n + 2))
    history = dict(tuple(known.groupby("u")))
    for u, wanted in liked.items():
        past = history[u]
        picks = top_n(model, past.i.to_numpy(), past.rating.to_numpy(), n)
        good = np.array([p in wanted for p in picks], dtype=float)
        precision.append(good.sum() / n)
        recall.append(good.sum() / len(wanted))
        hit.append(good.any())
        ideal = discount[:min(len(wanted), n)].sum()
        ndcg.append((good * discount[:len(good)]).sum() / ideal)
        shown.update(picks.tolist())
    return {"precision": np.mean(precision), "recall": np.mean(recall),
            "hit_rate": np.mean(hit), "ndcg": np.mean(ndcg),
            "coverage": len(shown) / n_items, "users": len(precision)}
