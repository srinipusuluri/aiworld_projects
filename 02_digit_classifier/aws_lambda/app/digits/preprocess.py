"""Make a drawing or photo look like an MNIST picture."""
import numpy as np
from PIL import Image


def to_mnist(picture):
    """Accept a PIL image; return a 28x28 float array, or None if blank."""
    if picture.mode in ("RGBA", "LA", "P"):  # flatten transparency on white
        picture = picture.convert("RGBA")
        white = Image.new("RGBA", picture.size, "white")
        picture = Image.alpha_composite(white, picture)
    a = np.asarray(picture.convert("L"), dtype="float32") / 255.0

    # 1. MNIST is white ink on black. Flip dark-on-light pictures.
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    if np.median(border) > 0.5:
        a = 1.0 - a

    # 2. Remove the paper colour and faint noise, then stretch contrast.
    a = np.clip(a - np.median(a), 0, None)
    if a.max() < 0.2:
        return None
    a /= a.max()
    a[a < 0.2] = 0

    # 3. Cut out the digit.
    rows, cols = np.nonzero(a)
    a = a[rows.min():rows.max() + 1, cols.min():cols.max() + 1]

    # 4. Shrink so the longer side is 20 pixels, keeping the shape.
    scale = 20 / max(a.shape)
    size = (max(1, round(a.shape[1] * scale)),
            max(1, round(a.shape[0] * scale)))
    small = Image.fromarray((a * 255).astype("uint8")).resize(
        size, Image.Resampling.LANCZOS)
    small = np.asarray(small, dtype="float32") / 255.0

    # 5. Place it so the 'centre of mass' of the ink is in the middle.
    total = small.sum()
    if total == 0:  # the ink vanished when shrinking (extremely thin pictures)
        return None
    cy = (small.sum(axis=1) * np.arange(small.shape[0])).sum() / total
    cx = (small.sum(axis=0) * np.arange(small.shape[1])).sum() / total
    top = int(np.clip(round(14 - cy), 0, 28 - small.shape[0]))
    left = int(np.clip(round(14 - cx), 0, 28 - small.shape[1]))
    out = np.zeros((28, 28), dtype="float32")
    out[top:top + small.shape[0], left:left + small.shape[1]] = small
    return out


def naive(picture):
    """The tempting shortcut: just resize. Used to show why it fails."""
    a = np.asarray(picture.convert("L").resize((28, 28)), dtype="float32")
    a /= 255.0
    return 1.0 - a if np.median(a) > 0.5 else a
