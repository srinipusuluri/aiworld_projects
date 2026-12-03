import numpy as np

from digits.data import load

data = load()
for name, (x, y) in data.items():
    print(f"{name:<6}{x.shape}  labels {np.bincount(y).min()}"
          f" to {np.bincount(y).max()} per digit")
x, y = data["train"]
print(f"\nfirst label: {y[0]}   pixel range {x.min()} to {x.max()}")
for row in x[0][4:24:2]:  # every second row, as text art
    print("".join(" .:*#"[int(v * 4.99)] * 2 for v in row[4:24]))
