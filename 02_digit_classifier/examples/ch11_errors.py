from digits.data import load
from digits.evaluate import (confidence_table, confusion, per_digit,
                             probabilities)
from digits.predictor import load_model

x, y = load()["test"]
p = probabilities(load_model(), x)
table = confusion(y, p.argmax(axis=1))
precision, recall = per_digit(table)
print("digit  precision  recall")
for d in range(10):
    print(f"{d:>5}{precision[d]:>11.4f}{recall[d]:>8.4f}")

pairs = [(table[a, b], a, b) for a in range(10) for b in range(10) if a != b]
print("\nMost common mix-ups:")
for count, a, b in sorted(pairs, reverse=True)[:4]:
    print(f"  true {a} read as {b}: {count} times")

print("\nconfidence      pictures   correct")
for low, high, count, right in confidence_table(p, y):
    print(f"{low:>4.0%} to {high:<5.0%}{count:>9,}{right:>10.1%}")
