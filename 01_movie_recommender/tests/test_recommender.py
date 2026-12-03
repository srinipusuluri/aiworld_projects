"""Run with: python -m unittest -v"""
import unittest

import numpy as np

from recommender.data import split
from recommender.engine import Engine
from recommender.hybrid import scale


class RecommenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = Engine()

    def test_split_never_trains_on_the_future(self):
        train, _, test = split(self.engine.ratings)
        last_seen = train.groupby("u").timestamp.max()
        first_hidden = test.groupby("u").timestamp.min()
        self.assertTrue((last_seen <= first_hidden).all())

    def test_never_recommends_a_seen_movie(self):
        items, stars = self.engine.user(1)
        picks = [i for i, _ in self.engine.recommend(items, stars)]
        self.assertEqual(len(picks), 10)
        self.assertFalse(set(picks) & set(items))

    def test_sequel_is_similar(self):
        i = self.engine.search("Toy Story (1995)")[0]
        titles = [self.engine.title(j) for j, _ in self.engine.similar(i)]
        self.assertIn("Toy Story 2 (1999)", titles)

    def test_works_for_a_brand_new_person(self):
        items = self.engine.search("Matrix", 1)
        self.assertTrue(self.engine.recommend(items, np.array([5.0])))

    def test_scale_handles_a_flat_list(self):
        self.assertTrue((scale(np.ones(4)) == 0).all())

    def test_unknown_user(self):
        with self.assertRaises(ValueError):
            self.engine.user(999999)


if __name__ == "__main__":
    unittest.main()
