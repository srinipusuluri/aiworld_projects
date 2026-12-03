"""Look beyond one accuracy number."""
import numpy as np
from scipy import ndimage


def probabilities(model, x):
    return model.predict(x, batch_size=512, verbose=0)


def confusion(truth, guess):
    """Rows: true digit. Columns: predicted digit."""
    table = np.zeros((10, 10), dtype=int)
    np.add.at(table, (truth, guess), 1)
    return table


def per_digit(table):
    """Precision and recall for each digit."""
    right = np.diag(table)
    precision = right / np.maximum(table.sum(axis=0), 1)
    recall = right / np.maximum(table.sum(axis=1), 1)
    return precision, recall


def shifted(x, pixels):
    """Slide every image right and down by 'pixels'."""
    moved = np.zeros_like(x)
    moved[:, pixels:, pixels:] = x[:, :28 - pixels, :28 - pixels]
    return moved


def rotated(x, degrees):
    turned = ndimage.rotate(x, degrees, axes=(1, 2), reshape=False, order=1)
    return np.clip(turned, 0, 1)


def confidence_table(p, truth, edges=(0, .5, .7, .9, .99, 1.01)):
    """When the model says it is X% sure, how often is it right?"""
    sure, right = p.max(axis=1), p.argmax(axis=1) == truth
    rows = []
    for low, high in zip(edges, edges[1:]):
        inside = (sure >= low) & (sure < high)
        if inside.any():
            rows.append((low, min(high, 1.0), int(inside.sum()),
                         float(right[inside].mean())))
    return rows
