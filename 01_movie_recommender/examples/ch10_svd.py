import numpy as np

from recommender.collaborative import SVDRecommender
from recommender.data import load

movies, ratings = load()
model = SVDRecommender().fit(ratings, 610, len(movies))
print("movie map   :", model.V.shape, "(factors x movies)")
picks = ["Matrix, The (1999)", "Inception (2010)"]
items = np.array([movies.index[movies.title == t][0] for t in picks])
score = model.scores(items, np.array([5.0, 5.0]))
score[items] = -np.inf
print("You liked   :", " + ".join(picks))
for i in (-score).argsort(kind="stable")[:5]:
    print("  suggestion:", movies.title[i])
