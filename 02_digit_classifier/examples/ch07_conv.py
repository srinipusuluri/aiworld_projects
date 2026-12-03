import numpy as np
from scipy.signal import correlate2d

picture = np.zeros((6, 6))
picture[:, 3:] = 1                      # dark on the left, bright right
edge = np.array([[-1, 0, 1],
                 [-1, 0, 1],
                 [-1, 0, 1]])           # looks for a vertical edge
found = correlate2d(picture, edge, mode="valid")
print("picture:")
print(picture.astype(int))
print("\nfilter response (large where the edge is):")
print(found.astype(int))
pooled = found.reshape(2, 2, 2, 2).max(axis=(1, 3))
print("\nafter 2x2 max pooling:")
print(pooled.astype(int))
