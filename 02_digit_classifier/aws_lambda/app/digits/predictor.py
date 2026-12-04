"""Load a saved model and read one picture."""
from pathlib import Path

import keras

from .preprocess import to_mnist

MODELS = Path(__file__).resolve().parent.parent / "models"
UNSURE = 0.80  # below this we admit doubt


def load_model(name="cnn_augmented"):
    path = MODELS / f"{name}.keras"
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. Run: python train_all.py")
    return keras.models.load_model(path)


def read_digit(model, picture):
    """Return (digit, probabilities, 28x28 image), or None if blank."""
    small = to_mnist(picture)
    if small is None:
        return None
    p = model.predict(small[None], verbose=0)[0]
    return int(p.argmax()), p, small
