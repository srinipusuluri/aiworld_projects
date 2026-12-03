# Project 1: Smart Movie Recommender

Recommends movies from 100,836 real ratings, explains its picks, and runs in the
terminal or as a web app.

📘 **[Read the project book (PDF, 38 pages)](AI_Sunday_Project01_Smart_Movie_Recommender.pdf)**

<img src="docs/app_foryou.png" alt="The Streamlit web app showing recommendations" width="600">

## Setup

Python 3.11 or newer (tested with 3.14).

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py similar "Toy Story"               # movies like this one
python main.py me "Matrix" "Inception"           # recommend from your likes
python main.py user 1                            # recommend for a dataset user
streamlit run app.py                             # web app
python run_evaluation.py                         # tune and evaluate
python -m unittest -v                            # tests
python -m examples.ch04_data                     # chapter examples
```

## How it fits together

<img src="docs/architecture.png" alt="Architecture diagram" width="650">

## Results

Top-10 lists, scored on each user's newest 20% of ratings (592 users).

| Model | Precision@10 | Recall@10 | Hit rate | NDCG@10 | Coverage |
|-------|---:|---:|---:|---:|---:|
| Top-rated (Bayesian) | 0.051 | 0.039 | 0.291 | 0.064 | 0.006 |
| Most liked | 0.060 | 0.050 | 0.321 | 0.078 | 0.009 |
| Content-based | 0.007 | 0.010 | 0.071 | 0.010 | 0.247 |
| Item neighbours | 0.084 | 0.075 | 0.431 | 0.104 | 0.023 |
| SVD | 0.091 | 0.085 | 0.453 | 0.114 | 0.035 |
| Hybrid | 0.091 | 0.086 | 0.461 | 0.114 | 0.027 |

The hybrid is about level with SVD alone. These figures come from one dataset and
one split, so treat small differences as ties.

## Data and credits

The [MovieLens latest-small](https://grouplens.org/datasets/movielens/) dataset is
downloaded into `data/` on first run and is not stored in this repository. It has
its own licence: research use with acknowledgement; commercial use needs
permission from GroupLens. This project is not endorsed by GroupLens or the
University of Minnesota.

> F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets: History
> and Context. ACM TiiS 5(4). https://doi.org/10.1145/2827872
