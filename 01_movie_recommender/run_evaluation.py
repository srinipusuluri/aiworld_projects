"""Tune on the validation ratings, then report once on the test ratings."""
import pandas as pd

from recommender.collaborative import ItemKNN, SVDRecommender
from recommender.content import ContentBased
from recommender.data import load, split
from recommender.evaluate import ranking_report
from recommender.hybrid import Hybrid
from recommender.popularity import MostLiked, Popularity
from recommender.ratings_model import (Biases, GlobalMean,
                                       MatrixFactorisation, rmse)

movies, ratings = load()
size = int(ratings.u.max()) + 1, len(movies)
train, valid, test = split(ratings)
both = pd.concat([train, valid])  # used for the final test
print(f"train {len(train):,}  validation {len(valid):,}  test {len(test):,}")


def best(label, make, settings):
    """Try each setting on validation data and return the winner."""
    results = {}
    for x in settings:
        model = make(x).fit(train, *size)
        results[x] = ranking_report(model, train, valid, size[1])["ndcg"]
        print(f"  {label}={x}: validation NDCG@10 = {results[x]:.4f}")
    return max(results, key=results.get)


print("\nTuning item neighbours")
k = best("k", lambda x: ItemKNN(k=x), [10, 25, 50, 100, 200, 400])
print("Tuning SVD factors")
f = best("factors", SVDRecommender, [5, 10, 20, 40, 80])

content = ContentBased(movies)
parts = {"knn": ItemKNN(k=k).fit(train, *size),
         "svd": SVDRecommender(f).fit(train, *size), "content": content}
mixes = [(1, 0, 0), (0, 1, 0), (.5, .5, 0), (.5, .4, .1), (.4, .4, .2),
         (.6, .3, .1), (.3, .6, .1)]
print("Tuning hybrid weights (knn, svd, content)")
scored = {}
for mix in mixes:
    model = Hybrid(parts, dict(zip(parts, mix)))
    scored[mix] = ranking_report(model, train, valid, size[1])["ndcg"]
    print(f"  {mix}: validation NDCG@10 = {scored[mix]:.4f}")
mix = max(scored, key=scored.get)
print(f"Chosen: k={k}, factors={f}, weights={mix}")

final = {"Top-rated (Bayesian)": Popularity(), "Most liked": MostLiked(),
         "Content-based": content, "Item neighbours": ItemKNN(k=k),
         "SVD": SVDRecommender(f)}
for model in final.values():
    model.fit(both, *size)
final["Hybrid"] = Hybrid(
    {"knn": final["Item neighbours"], "svd": final["SVD"],
     "content": content}, dict(zip(parts, mix)))

print("\nTEST: top-10 lists")
print(f"{'model':<22}{'P@10':>7}{'R@10':>7}{'Hit':>7}{'NDCG':>7}{'Cover':>7}")
for name, model in final.items():
    m = ranking_report(model, both, test, size[1])
    print(f"{name:<22}{m['precision']:>7.3f}{m['recall']:>7.3f}"
          f"{m['hit_rate']:>7.3f}{m['ndcg']:>7.3f}{m['coverage']:>7.3f}")
print("users scored:", m["users"])

print("\nTuning matrix factorisation (validation RMSE)")
grid = {}
for factors in (2, 10, 30):
    for reg in (4.0, 8.0, 15.0, 25.0):
        model = MatrixFactorisation(factors, reg).fit(train, *size)
        grid[factors, reg] = rmse(model.predict(valid.u, valid.i),
                                  valid.rating)
        print(f"  factors={factors:<3} reg={reg:<5} "
              f"RMSE={grid[factors, reg]:.4f}")
factors, reg = min(grid, key=grid.get)

print("\nTEST: star prediction (lower is better)")
for name, model in [("Global average", GlobalMean()), ("Biases only", Biases()),
                    (f"Factorisation ({factors}, {reg})",
                     MatrixFactorisation(factors, reg))]:
    model.fit(both, *size)
    p = model.predict(test.u.to_numpy(), test.i.to_numpy())
    print(f"{name:<28} RMSE {rmse(p, test.rating):.4f}   "
          f"MAE {abs(p - test.rating).mean():.4f}")
