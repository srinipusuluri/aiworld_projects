import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# rows: people, columns: movies. 1 means "liked it"
names = ["Matrix", "Inception", "Frozen", "Moana"]
liked = np.array([[1, 1, 0, 0],    # Asha
                  [1, 1, 0, 0],    # Ben
                  [0, 0, 1, 1],    # Chen
                  [1, 0, 1, 1]])   # Dee
sim = cosine_similarity(liked.T)   # compare columns (movies)
print(" " * 10 + "".join(f"{n:>11}" for n in names))
for name, row in zip(names, sim):
    print(f"{name:<10}" + "".join(f"{v:>11.2f}" for v in row))
