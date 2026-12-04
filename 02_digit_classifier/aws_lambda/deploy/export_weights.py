"""Copy the CNN weights from the Keras file into a plain NumPy file."""
from pathlib import Path

import keras
import numpy as np

MODELS = Path(__file__).resolve().parent.parent / "app" / "models"
model = keras.models.load_model(MODELS / "cnn_augmented.keras")

weights = {}
layers = [l for l in model.layers
          if l.__class__.__name__ in ("Conv2D", "Dense")]
for number, layer in enumerate(layers, 1):
    weights[f"k{number}"], weights[f"b{number}"] = layer.get_weights()

target = MODELS / "cnn_weights.npz"
np.savez_compressed(target, **weights)
print(f"{len(layers)} layers, {sum(w.size for w in weights.values()):,} weights")
print(f"{target.name}: {target.stat().st_size / 1024:.0f} KB")
