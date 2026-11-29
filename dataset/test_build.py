import unittest

from build import measures


class MoodMeasuresTests(unittest.TestCase):
    def test_vader_precision_and_dip_boundary(self):
        class Scorer:
            def __init__(self, middle):
                self.scores = iter([0.04] * 3 + [middle] * 9 + [0.04] * 3)

            def polarity_scores(self, sentence):
                return {"compound": next(self.scores)}

        prose = [" ".join(["The door creaked."] * 15)]
        exactly_at_dip = measures(prose, set(), Scorer(0.01))
        halfway_rounding = measures(prose, set(), Scorer(0.0105))
        self.assertEqual(exactly_at_dip["dips in the middle"], 0)
        self.assertEqual(halfway_rounding["mood in middle"], 0.010)
