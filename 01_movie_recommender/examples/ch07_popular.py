from recommender.data import load
from recommender.popularity import Popularity

movies, ratings = load()
size = 610, len(movies)
for m in (0, 20):
    model = Popularity(m=m).fit(ratings, *size)
    print(f"\nTop 5 with m = {m}")
    for i in (-model.score).argsort(kind="stable")[:5]:
        print(f"  {model.score[i]:.2f}  ({int(model.count[i]):>3} votes)  "
              f"{movies.title[i]}")
