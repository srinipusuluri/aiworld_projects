"""Collaborative filtering: learn from the behaviour of many people."""
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize

from .data import matrix

LIKE = 4.0  # 4 stars or more counts as 'liked'


class ItemKNN:
    """'People who liked this also liked that.'"""

    def __init__(self, k=200, shrink=10):
        self.k, self.shrink = k, shrink

    def fit(self, train, n_users, n_items):
        liked = matrix(train, n_users, n_items,
                       (train.rating >= LIKE).to_numpy())
        columns = normalize(liked, axis=0)
        sim = (columns.T @ columns).toarray()  # cosine similarity
        together = (liked.T @ liked).toarray()  # people who liked both
        sim *= together / (together + self.shrink)  # distrust tiny overlaps
        np.fill_diagonal(sim, 0)
        # keep only the k closest neighbours of every movie
        cut = -np.partition(-sim, self.k - 1, axis=0)[self.k - 1]
        sim[sim < cut] = 0
        self.sim = sim
        return self

    def scores(self, items, stars):
        mine = items[stars >= LIKE]
        return self.sim[:, mine].sum(axis=1)

    def because(self, items, stars, target, top=2):
        """Which of your liked movies pushed 'target' up the list?"""
        mine = items[stars >= LIKE]
        push = self.sim[target, mine]
        order = np.argsort(-push)[:top]
        return [mine[j] for j in order if push[j] > 0]


class SVDRecommender:
    """Compress the like-matrix into a few hidden 'taste' dimensions."""

    def __init__(self, factors=10):
        self.factors = factors

    def fit(self, train, n_users, n_items):
        liked = matrix(train, n_users, n_items,
                       (train.rating >= LIKE).to_numpy())
        self.svd = TruncatedSVD(self.factors, n_iter=15, random_state=42)
        self.svd.fit(liked)
        self.V = self.svd.components_  # factors x movies
        return self

    def scores(self, items, stars):
        mine = (stars >= LIKE).astype(float)
        taste = self.V[:, items] @ mine  # where you sit in taste space
        return taste @ self.V  # how close each movie is to you
