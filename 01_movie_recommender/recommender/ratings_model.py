"""Predict the exact star rating with matrix factorisation (ALS)."""
import numpy as np


def rmse(predicted, actual):
    return float(np.sqrt(np.mean((predicted - actual) ** 2)))


class GlobalMean:
    """The simplest guess: everyone gives every movie the average."""

    def fit(self, train, n_users, n_items):
        self.mu = train.rating.mean()
        return self

    def predict(self, u, i):
        return np.full(len(u), self.mu)


class MatrixFactorisation:
    """rating = average + user bias + movie bias + (user . movie)"""

    def __init__(self, factors=30, reg=15.0, epochs=15, seed=42):
        self.factors, self.reg = factors, reg
        self.epochs, self.seed = epochs, seed

    def fit(self, train, n_users, n_items, watch=None):
        u, i = train.u.to_numpy(), train.i.to_numpy()
        r = train.rating.to_numpy()
        rng = np.random.default_rng(self.seed)
        self.mu = r.mean()
        self.bu, self.bi = np.zeros(n_users), np.zeros(n_items)
        self.P = rng.normal(0, 0.1, (n_users, self.factors))
        self.Q = rng.normal(0, 0.1, (n_items, self.factors))
        by_user = [np.flatnonzero(u == k) for k in range(n_users)]
        order = np.argsort(i, kind="stable")
        by_item = np.split(order, np.searchsorted(i[order],
                                                  np.arange(1, n_items)))
        self.history = []
        for _ in range(self.epochs):
            # hold movies fixed and solve each user, then swap
            self._solve(by_user, i, r - self.mu - self.bi[i],
                        self.Q, self.bu, self.P)
            self._solve(by_item, u, r - self.mu - self.bu[u],
                        self.P, self.bi, self.Q)
            row = [rmse(self.predict(u, i), r)]
            if watch is not None:
                row.append(rmse(self.predict(watch.u, watch.i), watch.rating))
            self.history.append(row)
        return self

    def _solve(self, groups, other, target, F, bias, out):
        """One ridge regression per user (or per movie)."""
        penalty = self.reg * np.eye(self.factors + 1)
        for k, rows in enumerate(groups):
            if len(rows) == 0:
                bias[k], out[k] = 0, 0
                continue
            A = np.c_[np.ones(len(rows)), F[other[rows]]]
            w = np.linalg.solve(A.T @ A + penalty, A.T @ target[rows])
            bias[k], out[k] = w[0], w[1:]

    def predict(self, u, i):
        u, i = np.asarray(u), np.asarray(i)
        p = (self.mu + self.bu[u] + self.bi[i]
             + np.sum(self.P[u] * self.Q[i], axis=1))
        return np.clip(p, 0.5, 5.0)


class Biases(MatrixFactorisation):
    """Only the averages: generous users and well-loved movies."""

    def __init__(self, reg=8.0, epochs=15):
        super().__init__(factors=0, reg=reg, epochs=epochs)
