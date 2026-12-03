"""Change one setting at a time and judge on validation images only."""
import json
from pathlib import Path

import numpy as np

from digits import models
from digits.data import load
from digits.training import fit, score

data = load()
results = {}


def sweep(label, values, make, epochs=8):
    results[label] = {}
    print(f"\n{label}")
    for value in values:
        model, history, seconds = fit(lambda: make(value), data, epochs)
        accuracy = score(model, data["val"])
        results[label][str(value)] = accuracy
        print(f"  {value!s:<7} validation accuracy {accuracy:.4f}")


sweep("hidden units", [8, 32, 128, 512], lambda v: models.mlp(hidden=v))
sweep("learning rate", [0.0001, 0.001, 0.01, 0.1],
      lambda v: models.mlp(rate=v))
sweep("dropout", [0.0, 0.2, 0.5, 0.8], lambda v: models.mlp(dropout=v))

print("\nHow much does luck matter? Same model, three random seeds")
results["seeds"] = {}
for name, make in [("mlp", models.mlp), ("cnn", models.cnn)]:
    runs = [score(fit(make, data, 8, seed=s)[0], data["val"])
            for s in (1, 2, 3)]
    results["seeds"][name] = runs
    print(f"  {name}: " + "  ".join(f"{r:.4f}" for r in runs)
          + f"   spread {np.ptp(runs):.4f}")

out = Path(__file__).resolve().parent / "results" / "experiments.json"
out.write_text(json.dumps(results, indent=1))
