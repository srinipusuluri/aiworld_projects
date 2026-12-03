"""Save a few pictures in samples/ so you can try predict.py."""
from pathlib import Path

from PIL import Image

from digits.data import load

out = Path(__file__).resolve().parent.parent / "samples"
out.mkdir(exist_ok=True)
x, y = load()["test"]
for i in (0, 1, 2):
    ink = Image.fromarray((255 - x[i] * 255).astype("uint8"))
    page = Image.new("L", (400, 300), 255)
    page.paste(ink.resize((180, 180)), (30 + 60 * i, 40))
    page.save(out / f"digit_{i}.png")
    print(f"samples/digit_{i}.png  (true label {y[i]})")
