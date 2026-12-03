"""Train every model, then report once on the test images."""
import json
import time
from pathlib import Path

from digits import models
from digits.data import load
from digits.scratch import ScratchNet
from digits.training import fit, score

HERE = Path(__file__).resolve().parent
(HERE / "models").mkdir(exist_ok=True)
(HERE / "results").mkdir(exist_ok=True)

data = load()
print({name: len(pair[1]) for name, pair in data.items()})
report = {}

print("\nNumPy network from scratch")
began = time.time()
net = ScratchNet()
history = net.fit(*data["train"], *data["val"], epochs=10)
for epoch, (loss, accuracy) in enumerate(history, 1):
    print(f"  epoch {epoch:>2}: val loss {loss:.4f}  "
          f"val accuracy {accuracy:.4f}")
report["scratch"] = {
    "history": {"val_loss": [h[0] for h in history],
                "val_accuracy": [h[1] for h in history]},
    "val": history[-1][1], "test": net.accuracy(*data["test"]),
    "params": 784 * 128 + 128 + 128 * 10 + 10,
    "seconds": time.time() - began}

builders = {"linear": models.linear, "mlp": models.mlp,
            "cnn": models.cnn,
            "cnn_augmented": lambda: models.cnn(augment=True)}
for name, build in builders.items():
    epochs = 20 if name == "cnn_augmented" else 12
    model, history, seconds = fit(build, data, epochs=epochs)
    model.save(HERE / "models" / f"{name}.keras")
    report[name] = {
        "history": history, "seconds": seconds,
        "epochs": len(history["loss"]), "params": model.count_params(),
        "val": score(model, data["val"]),
        "test": score(model, data["test"])}
    print(f"\n{name}: trained {len(history['loss'])} epochs "
          f"in {seconds:.0f} s")

print(f"\n{'model':<15}{'weights':>10}{'val':>9}{'test':>9}{'errors':>8}")
for name, r in report.items():
    print(f"{name:<15}{r['params']:>10,}{r['val']:>9.4f}{r['test']:>9.4f}"
          f"{round((1 - r['test']) * 10000):>8}")
(HERE / "results" / "metrics.json").write_text(json.dumps(report, indent=1))
