from recommender.data import load

movies, ratings = load()
print("movies :", f"{len(movies):,}")
print("ratings:", f"{len(ratings):,}")
print("users  :", ratings.u.nunique())
filled = len(ratings) / (ratings.u.nunique() * len(movies))
print(f"matrix filled: {filled:.1%}")
print()
print(movies[["title", "genres"]].head(3).to_string(index=False))
