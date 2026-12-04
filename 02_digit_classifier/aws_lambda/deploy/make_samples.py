"""Save one MNIST test picture of each digit as samples/digit_N.png."""
from pathlib import Path

import keras
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "samples"
OUT.mkdir(exist_ok=True)
(_, _), (x, y) = keras.datasets.mnist.load_data()
for digit in range(10):
    picture = Image.fromarray(255 - x[(y == digit).argmax()])  # black on white
    picture.resize((280, 280), Image.Resampling.NEAREST).save(OUT / f"digit_{digit}.png")
print("10 pictures saved in samples/")
