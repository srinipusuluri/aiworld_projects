import numpy as np
from PIL import Image

from digits.data import load
from digits.predictor import load_model
from digits.preprocess import naive, to_mnist

model = load_model()
x, y = load()["test"]


def photo(small):
    """A small digit near the corner of a big white page."""
    ink = Image.fromarray((255 - small * 255).astype("uint8"))
    page = Image.new("L", (400, 300), 255)
    page.paste(ink.resize((120, 120)), (20, 15))
    return page


pages = [photo(x[i]) for i in range(200)]
for name, method in [("just resize", naive), ("full pipeline", to_mnist)]:
    batch = np.stack([method(page) for page in pages])
    guess = model.predict(batch, verbose=0).argmax(axis=1)
    print(f"{name:<14}{(guess == y[:200]).mean():.1%} of 200 pages read")
