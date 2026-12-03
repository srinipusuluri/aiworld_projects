import numpy as np

from digits.scratch import softmax

inputs = np.array([0.9, 0.1, 0.8])     # three pixel values
weights = np.array([2.0, -1.0, 1.5])   # what the neuron cares about
bias = -1.0
total = inputs @ weights + bias
print(f"weighted sum  : {total:.2f}")
print(f"after ReLU    : {max(0, total):.2f}")

scores = np.array([[2.0, 1.0, 0.1]])   # raw scores for three classes
p = softmax(scores)[0]
print("softmax       :", p.round(3), " sum =", p.sum().round(3))
print(f"loss if class 0 is true: {-np.log(p[0]):.3f}")
print(f"loss if class 2 is true: {-np.log(p[2]):.3f}")
