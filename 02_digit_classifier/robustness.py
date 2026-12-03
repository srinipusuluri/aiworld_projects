"""What happens when test digits are moved or turned?"""
import json
from pathlib import Path

from digits.data import load
from digits.evaluate import rotated, shifted
from digits.predictor import load_model
from digits.training import score

x, y = load()["test"]
names = ["mlp", "cnn", "cnn_augmented"]
nets = {n: load_model(n) for n in names}
results = {}
for label, change, amounts in [("shift", shifted, [0, 1, 2, 3, 4]),
                               ("rotate", rotated, [0, 10, 20, 30, 45])]:
    print(f"\n{label:<8}" + "".join(f"{n:>15}" for n in names))
    results[label] = {"amounts": amounts, **{n: [] for n in names}}
    for amount in amounts:
        changed = change(x, amount)
        row = [score(nets[n], (changed, y)) for n in names]
        for n, value in zip(names, row):
            results[label][n].append(value)
        print(f"{amount:<8}" + "".join(f"{v:>15.4f}" for v in row))

out = Path(__file__).resolve().parent / "results" / "robustness.json"
out.write_text(json.dumps(results, indent=1))
