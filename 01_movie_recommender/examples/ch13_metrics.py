import numpy as np

# 1 = the user really did like this suggestion later
good = np.array([1, 0, 0, 1, 0, 0, 0, 0, 0, 0])
wanted = 5                         # movies the user liked in the test part
discount = 1 / np.log2(np.arange(2, 12))
print(f"precision@10 = {good.sum() / 10:.2f}")
print(f"recall@10    = {good.sum() / wanted:.2f}")
print(f"hit          = {int(good.any())}")
ndcg = (good * discount).sum() / discount[:wanted].sum()
print(f"NDCG@10      = {ndcg:.3f}")
