"""Blend several recommenders and turn scores into a top-N list."""
import numpy as np


def scale(s):
    """Squash any score list into the range 0..1 so lists can be added."""
    span = s.max() - s.min()
    return (s - s.min()) / span if span > 0 else np.zeros_like(s)


class Hybrid:
    def __init__(self, models, weights):
        self.models, self.weights = models, weights

    def fit(self, train, n_users, n_items):
        for model in self.models.values():
            model.fit(train, n_users, n_items)
        return self

    def scores(self, items, stars):
        return sum(w * scale(self.models[name].scores(items, stars))
                   for name, w in self.weights.items())


def top_n(model, items, stars, n=10, allowed=None):
    """Best n movies the user has not rated yet."""
    s = np.array(model.scores(items, stars), dtype=float)
    s[items] = -np.inf  # never recommend what was already seen
    if allowed is not None:
        s[~allowed] = -np.inf
    best = np.argpartition(-s, n)[:n]
    best = best[np.argsort(-s[best], kind="stable")]
    return best[np.isfinite(s[best])]
