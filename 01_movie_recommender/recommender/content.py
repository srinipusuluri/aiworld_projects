"""Content-based filtering: recommend movies that look like your favourites."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize


def describe(row):
    """Turn one movie into a small 'document' of words."""
    genres = row.genres.replace("-", "").replace("|", " ")
    decade = "" if np.isnan(row.year) else f"decade{int(row.year // 10 * 10)}"
    return f"{genres} {genres} {decade} {row.tags}"  # genres count twice


class ContentBased:
    def __init__(self, movies):
        text = movies.apply(describe, axis=1)
        self.vectorizer = TfidfVectorizer(stop_words="english", min_df=2)
        self.X = self.vectorizer.fit_transform(text)  # movies x words

    def fit(self, train, n_users, n_items):
        return self  # nothing to learn from ratings

    def similar(self, i):
        """Cosine similarity of movie i to every movie."""
        return (self.X @ self.X[i].T).toarray().ravel()

    def scores(self, items, stars):
        weight = stars - 3.0  # 5 stars pulls towards, 1 star pushes away
        taste = normalize((weight @ self.X[items]).reshape(1, -1))
        return np.asarray(self.X @ taste.T).ravel()
