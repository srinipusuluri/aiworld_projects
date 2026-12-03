"""One object that loads data, trains the models and answers questions."""
import numpy as np

from .collaborative import ItemKNN, SVDRecommender
from .content import ContentBased
from .data import load, profile
from .hybrid import Hybrid, top_n
from .popularity import MostLiked, Popularity

WEIGHTS = {"knn": 0.6, "svd": 0.3, "content": 0.1}


class Engine:
    def __init__(self):
        self.movies, self.ratings = load()
        self.n_users = int(self.ratings.u.max()) + 1
        self.n_items = len(self.movies)
        parts = {"knn": ItemKNN(), "svd": SVDRecommender(),
                 "content": ContentBased(self.movies)}
        self.hybrid = Hybrid(parts, WEIGHTS)
        self.hybrid.fit(self.ratings, self.n_users, self.n_items)
        self.models = {"hybrid": self.hybrid, **parts}
        for name, model in (("popular", MostLiked()), ("top-rated",
                                                        Popularity())):
            self.models[name] = model.fit(self.ratings, self.n_users,
                                          self.n_items)
        count = np.bincount(self.ratings.i, minlength=self.n_items)
        self.count = count

    def search(self, text, limit=10):
        """Find movies by part of their title, most-rated first."""
        found = self.movies.title.str.contains(text, case=False, regex=False)
        idx = np.flatnonzero(found)
        return idx[np.argsort(-self.count[idx], kind="stable")][:limit]

    def title(self, i):
        return self.movies.title.iat[i]

    def user(self, user_id):
        rows = self.ratings[self.ratings.userId == user_id]
        if rows.empty:
            raise ValueError(f"No user with id {user_id}")
        return profile(self.ratings, rows.u.iat[0])

    def recommend(self, items, stars, n=10, model="hybrid", min_ratings=5):
        """Return [(movie number, [reasons])]."""
        picks = top_n(self.models[model], items, stars, n,
                      allowed=self.count >= min_ratings)
        knn = self.models["knn"]
        return [(i, knn.because(items, stars, i)) for i in picks]

    def similar(self, i, n=10, by="knn", min_ratings=5):
        if by == "content":
            s = self.models["content"].similar(i)
        else:
            s = self.models["knn"].sim[:, i].copy()
        s[i] = -1
        s[self.count < min_ratings] = -1
        # break ties with the number of ratings
        order = np.lexsort((-self.count, -s))[:n]
        return [(j, float(s[j])) for j in order if s[j] > 0]
