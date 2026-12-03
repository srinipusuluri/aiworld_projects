import numpy as np

from recommender.engine import Engine

engine = Engine()
items, stars = engine.user(1)
print(f"User 1 has rated {len(items)} movies.\n")
for name in ("popular", "content", "knn", "svd", "hybrid"):
    picks = engine.recommend(items, stars, n=3, model=name)
    print(f"{name:<8}", " | ".join(engine.title(i)[:-7] for i, _ in picks))
