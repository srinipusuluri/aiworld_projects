"""Baseline: recommend what the crowd already likes."""
import numpy as np


class Popularity:
    """Bayesian average: a movie needs many votes to earn a high score."""

    def __init__(self, m=20):
        self.m = m  # number of 'imaginary' average votes added to each movie

    def fit(self, train, n_users, n_items):
        stats = train.groupby("i").rating.agg(["count", "mean"])
        self.count = np.zeros(n_items)
        self.mean = np.zeros(n_items)
        self.count[stats.index] = stats["count"]
        self.mean[stats.index] = stats["mean"]
        c = train.rating.mean()
        self.score = ((self.count * self.mean + self.m * c)
                      / np.maximum(self.count + self.m, 1))
        self.score[self.count == 0] = 0  # never rated: nothing to go on
        return self

    def scores(self, items, stars):
        return self.score  # the same list for everybody


class MostLiked(Popularity):
    """Rank by how many people gave 4 stars or more."""

    def fit(self, train, n_users, n_items):
        super().fit(train, n_users, n_items)
        likes = train[train.rating >= 4].i.value_counts()
        self.score = np.zeros(n_items)
        self.score[likes.index] = likes.to_numpy()
        return self
