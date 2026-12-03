"""Command-line front end. Try: python main.py similar "Toy Story" """
import argparse

import numpy as np

from recommender.engine import Engine


def show(engine, picks):
    for rank, (i, why) in enumerate(picks, 1):
        print(f"{rank:>2}. {engine.title(i)}")
        if why:
            print("      because you liked: "
                  + "; ".join(engine.title(j) for j in why))


def find(engine, text):
    found = engine.search(text, 1)
    if len(found) == 0:
        raise SystemExit(f"No movie title contains '{text}'")
    return found[0]


def main():
    p = argparse.ArgumentParser(description="Smart Movie Recommender")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("similar", help="movies like this one")
    s.add_argument("title")
    s.add_argument("--by", choices=["knn", "content"], default="knn")
    u = sub.add_parser("user", help="recommend for a dataset user")
    u.add_argument("id", type=int)
    u.add_argument("--model", default="hybrid",
                   choices=["hybrid", "knn", "svd", "content", "popular",
                            "top-rated"])
    m = sub.add_parser("me", help="recommend from movies you like")
    m.add_argument("titles", nargs="+")
    args = p.parse_args()

    engine = Engine()
    if args.command == "similar":
        i = find(engine, args.title)
        print(f"Movies similar to {engine.title(i)}:")
        for j, score in engine.similar(i, by=args.by):
            print(f"  {score:.3f}  {engine.title(j)}")
    elif args.command == "user":
        show(engine, engine.recommend(*engine.user(args.id),
                                      model=args.model))
    else:
        items = np.array([find(engine, t) for t in args.titles])
        print("You like:", "; ".join(engine.title(i) for i in items))
        show(engine, engine.recommend(items, np.full(len(items), 5.0)))


if __name__ == "__main__":
    main()
