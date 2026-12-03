"""Download, load and split the MovieLens 'latest-small' dataset."""
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
FILES = ("movies.csv", "ratings.csv", "tags.csv")


def ensure_data(data_dir=DATA_DIR):
    """Fetch the dataset once; later runs reuse the local copy."""
    data_dir = Path(data_dir)
    if all((data_dir / name).exists() for name in FILES):
        return data_dir
    data_dir.mkdir(parents=True, exist_ok=True)
    archive = data_dir / "ml-latest-small.zip"
    if not archive.exists():
        print("Downloading MovieLens (about 1 MB)...")
        urllib.request.urlretrieve(URL, archive)
    with zipfile.ZipFile(archive) as z:
        for name in FILES:  # extract only the files we need
            (data_dir / name).write_bytes(z.read("ml-latest-small/" + name))
    return data_dir


def load(data_dir=DATA_DIR):
    """Return (movies, ratings). Rows are numbered: item 'i', user 'u'."""
    d = ensure_data(data_dir)
    movies = pd.read_csv(d / "movies.csv")
    ratings = pd.read_csv(d / "ratings.csv")
    tags = pd.read_csv(d / "tags.csv")

    movies["year"] = movies.title.str.extract(r"\((\d{4})\)\s*$")[0].astype(float)
    words = (tags.dropna(subset=["tag"])
                 .groupby("movieId").tag
                 .apply(lambda t: " ".join(t.str.lower())))
    movies["tags"] = movies.movieId.map(words).fillna("")

    item_of = {m: i for i, m in enumerate(movies.movieId)}
    ratings["i"] = ratings.movieId.map(item_of)
    ratings["u"] = ratings.userId.astype("category").cat.codes
    return movies, ratings


def split(ratings, val=0.10, test=0.20):
    """For every user: oldest ratings train, newer validate, newest test."""
    r = ratings.sort_values(["u", "timestamp", "movieId"])
    position = r.groupby("u").cumcount()
    size = r.groupby("u").u.transform("size")
    fraction = (position + 0.5) / size
    train = r[fraction < 1 - val - test]
    valid = r[(fraction >= 1 - val - test) & (fraction < 1 - test)]
    held = r[fraction >= 1 - test]
    return train, valid, held


def matrix(ratings, n_users, n_items, values=None):
    """Sparse user x item matrix. By default the cells hold star ratings."""
    v = ratings.rating.to_numpy() if values is None else values
    m = csr_matrix((v.astype(np.float32), (ratings.u, ratings.i)),
                   shape=(n_users, n_items))
    m.eliminate_zeros()
    return m


def profile(ratings, u):
    """One user's history as two arrays: item numbers and their stars."""
    mine = ratings[ratings.u == u]
    return mine.i.to_numpy(), mine.rating.to_numpy()
