from recommender.collaborative import ItemKNN
from recommender.data import load

movies, ratings = load()
model = ItemKNN().fit(ratings, 610, len(movies))
i = movies.index[movies.title == "Toy Story (1995)"][0]
print("People who liked Toy Story also liked:")
for j in (-model.sim[:, i]).argsort(kind="stable")[:6]:
    print(f"  {model.sim[j, i]:.3f}  {movies.title[j]}")
