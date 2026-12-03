from recommender.data import load, split

movies, ratings = load()
train, valid, test = split(ratings)
for name, part in [("train", train), ("validation", valid), ("test", test)]:
    print(f"{name:<11}{len(part):>7,} ratings  {len(part)/len(ratings):.1%}")
