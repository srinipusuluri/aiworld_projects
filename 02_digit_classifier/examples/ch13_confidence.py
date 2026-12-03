import numpy as np

from digits.predictor import load_model

model = load_model()
rng = np.random.default_rng(0)
noise = rng.random((1, 28, 28)).astype("float32")
cross = np.zeros((1, 28, 28), "float32")
for k in range(4, 24):
    cross[0, k, k - 1:k + 2] = cross[0, k, 26 - k:29 - k] = 1
square = np.zeros((1, 28, 28), "float32")
square[0, 6:22, 6:22] = 1

print("Pictures that are NOT digits:")
for name, picture in [("random noise", noise), ("letter X", cross),
                      ("solid square", square)]:
    p = model.predict(picture, verbose=0)[0]
    print(f"  {name:<13} -> '{p.argmax()}' with {p.max():.1%} confidence")
