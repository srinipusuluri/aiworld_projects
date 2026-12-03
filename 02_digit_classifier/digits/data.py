"""Load MNIST: 70,000 small pictures of handwritten digits."""
import keras
import numpy as np


def load(seed=42):
    """Return a dict with 'train', 'val' and 'test' pairs (images, labels).

    Images are floats from 0 (black) to 1 (white), shape (n, 28, 28).
    Keras downloads the file once and keeps it in ~/.keras/datasets.
    """
    (x, y), (x_test, y_test) = keras.datasets.mnist.load_data()
    x = x.astype("float32") / 255.0
    x_test = x_test.astype("float32") / 255.0
    order = np.random.default_rng(seed).permutation(len(x))
    train, val = order[:50_000], order[50_000:]
    return {"train": (x[train], y[train]),
            "val": (x[val], y[val]),
            "test": (x_test, y_test)}
