from recommender.content import ContentBased, describe
from recommender.data import load

movies, ratings = load()
model = ContentBased(movies)
i = movies.index[movies.title == "Toy Story (1995)"][0]
print("document:", " ".join(describe(movies.loc[i]).split()))
print("matrix  :", model.X.shape, "(movies x words)")
sim = model.similar(i)
sim[i] = 0
print("\nClosest to Toy Story by content:")
for j in (-sim).argsort(kind="stable")[:5]:
    print(f"  {sim[j]:.3f}  {movies.title[j]}")
