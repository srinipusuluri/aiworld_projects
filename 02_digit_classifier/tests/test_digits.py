"""Run with: python -m unittest -v   (after python train_all.py)"""
import unittest

import numpy as np
from PIL import Image
from scipy import ndimage

from digits.data import load
from digits.predictor import load_model, read_digit
from digits.preprocess import to_mnist
from digits.scratch import ScratchNet
from digits.training import score


def as_photo(small, size=200, at=(10, 60)):
    """Fake a photo: dark ink, big, off-centre, on a white page."""
    ink = Image.fromarray((255 - small * 255).astype("uint8"))
    page = Image.new("L", (300, 300), 255)
    page.paste(ink.resize((size, size)), at)
    return page


class DigitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        cls.model = load_model("cnn_augmented")

    def test_split_sizes(self):
        sizes = [len(self.data[k][1]) for k in ("train", "val", "test")]
        self.assertEqual(sizes, [50_000, 10_000, 10_000])

    def test_backpropagation_matches_numerical_gradient(self):
        x, y = self.data["train"]
        x, y, net = x[:20].astype("float64"), y[:20], ScratchNet(hidden=8)
        grad = net.gradients(x, y)
        for name, index in [("W1", (400, 3)), ("W2", (2, 7)), ("b2", 4)]:
            weights, step = getattr(net, name), 1e-5
            old = weights[index]
            weights[index] = old + step
            up = net.loss(x, y)
            weights[index] = old - step
            down = net.loss(x, y)
            weights[index] = old
            self.assertAlmostEqual((up - down) / (2 * step),
                                   grad[name][index], places=6)

    def test_preprocess_centres_the_ink(self):
        small = to_mnist(as_photo(self.data["test"][0][0]))
        self.assertEqual(small.shape, (28, 28))
        cy, cx = ndimage.center_of_mass(small)
        self.assertLess(abs(cy - 14), 1.0)
        self.assertLess(abs(cx - 14), 1.0)

    def test_blank_page(self):
        self.assertIsNone(to_mnist(Image.new("L", (100, 100), 255)))

    def test_model_is_accurate(self):
        self.assertGreater(score(self.model, self.data["test"]), 0.98)

    def test_reads_fake_photos(self):
        x, y = self.data["test"]
        right = sum(read_digit(self.model, as_photo(x[i]))[0] == y[i]
                    for i in range(50))
        self.assertGreaterEqual(right, 47)


if __name__ == "__main__":
    unittest.main()
