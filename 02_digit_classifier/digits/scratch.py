"""A neural network written with NumPy only, so nothing is hidden."""
import numpy as np


def softmax(z):
    """Turn any scores into probabilities that add up to 1."""
    z = z - z.max(axis=1, keepdims=True)  # avoids overflow
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


class ScratchNet:
    """784 pixels -> hidden layer (ReLU) -> 10 digit probabilities."""

    def __init__(self, hidden=128, seed=42):
        self.rng = np.random.default_rng(seed)
        self.W1 = self.rng.normal(0, np.sqrt(2 / 784), (784, hidden))
        self.b1 = np.zeros(hidden)
        self.W2 = self.rng.normal(0, np.sqrt(2 / hidden), (hidden, 10))
        self.b2 = np.zeros(10)

    def forward(self, x):
        self.x = x.reshape(len(x), -1)
        self.h = np.maximum(0, self.x @ self.W1 + self.b1)  # ReLU
        return softmax(self.h @ self.W2 + self.b2)

    def loss(self, x, y):
        """Cross-entropy: large when the true digit gets a low probability."""
        p = self.forward(x)
        return float(-np.log(p[np.arange(len(y)), y] + 1e-12).mean())

    def gradients(self, x, y):
        """Backpropagation: how should each weight change?"""
        d = self.forward(x)
        d[np.arange(len(y)), y] -= 1  # prediction minus truth
        d /= len(y)
        dW2, db2 = self.h.T @ d, d.sum(axis=0)
        dh = (d @ self.W2.T) * (self.h > 0)  # pass blame backwards
        dW1, db1 = self.x.T @ dh, dh.sum(axis=0)
        return {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2}

    def fit(self, x, y, x_val, y_val, epochs=10, batch=64, rate=0.1):
        history = []
        for epoch in range(epochs):
            order = self.rng.permutation(len(x))
            for start in range(0, len(x), batch):
                pick = order[start:start + batch]
                for name, grad in self.gradients(x[pick], y[pick]).items():
                    getattr(self, name)[...] -= rate * grad  # step downhill
            history.append((self.loss(x_val, y_val),
                            self.accuracy(x_val, y_val)))
        return history

    def accuracy(self, x, y):
        return float((self.forward(x).argmax(axis=1) == y).mean())
