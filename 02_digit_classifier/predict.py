"""Command line: python predict.py my_digit.png [more.png ...]"""
import argparse

from PIL import Image

from digits.predictor import UNSURE, load_model, read_digit


def bars(p):
    """Show the three most likely digits as text bars."""
    for d in p.argsort()[::-1][:3]:
        print(f"   {d}  {'#' * round(p[d] * 30):<30} {p[d]:.1%}")


def main():
    parser = argparse.ArgumentParser(description="Read handwritten digits")
    parser.add_argument("pictures", nargs="+")
    parser.add_argument("--model", default="cnn_augmented",
                        choices=["linear", "mlp", "cnn", "cnn_augmented"])
    args = parser.parse_args()
    model = load_model(args.model)
    for path in args.pictures:
        answer = read_digit(model, Image.open(path))
        if answer is None:
            print(f"{path}: the picture looks blank")
            continue
        digit, p, _ = answer
        note = "" if p[digit] >= UNSURE else "  (not sure)"
        print(f"{path}: {digit}{note}")
        bars(p)


if __name__ == "__main__":
    main()
