"""Run the digit model, with TensorFlow or with NumPy only.

BACKEND=keras  loads models/cnn_augmented.keras (container image).
BACKEND=numpy  loads models/cnn_weights.npz     (small zip package).
"""
import os
from pathlib import Path

import numpy as np

MODELS = Path(__file__).resolve().parent / "models"
BACKEND = os.environ.get("BACKEND", "keras")


def _conv(x, kernel, bias):
    """3x3 convolution without padding, followed by ReLU."""
    windows = np.lib.stride_tricks.sliding_window_view(x, (3, 3), axis=(0, 1))
    out = np.einsum("hwcij,ijcf->hwf", windows, kernel, optimize=True)
    return np.maximum(out + bias, 0)


def _pool(x):
    """2x2 max pooling."""
    h, w, c = x.shape
    x = x[:h // 2 * 2, :w // 2 * 2]
    return x.reshape(h // 2, 2, w // 2, 2, c).max(axis=(1, 3))


def _load_numpy():
    w = np.load(MODELS / "cnn_weights.npz")

    def predict(small):
        x = small[:, :, None]
        x = _pool(_conv(x, w["k1"], w["b1"]))
        x = _pool(_conv(x, w["k2"], w["b2"]))
        x = np.maximum(x.reshape(-1) @ w["k3"] + w["b3"], 0)
        z = x @ w["k4"] + w["b4"]
        e = np.exp(z - z.max())
        return e / e.sum()

    return predict


def _load_keras():
    import keras

    model = keras.models.load_model(MODELS / "cnn_augmented.keras")

    def predict(small):
        # calling the model directly is much faster than model.predict
        return np.asarray(model(small[None], training=False))[0]

    return predict


def load():
    return _load_numpy() if BACKEND == "numpy" else _load_keras()
