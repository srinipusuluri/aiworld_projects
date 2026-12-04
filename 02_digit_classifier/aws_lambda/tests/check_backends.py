"""Do the NumPy and Keras versions agree on all 10,000 test digits?"""
import sys
from pathlib import Path

import keras
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
import backend  # noqa: E402

(_, _), (x, y) = keras.datasets.mnist.load_data()
x = x.astype("float32") / 255.0

model = keras.models.load_model(backend.MODELS / "cnn_augmented.keras")
big = model.predict(x, batch_size=512, verbose=0)
small_predict = backend._load_numpy()
small = np.array([small_predict(picture) for picture in x])

print(f"Keras accuracy:  {(big.argmax(1) == y).mean():.2%}")
print(f"NumPy accuracy:  {(small.argmax(1) == y).mean():.2%}")
print(f"Different answers: {(big.argmax(1) != small.argmax(1)).sum()}")
print(f"Largest probability difference: {np.abs(big - small).max():.1e}")
