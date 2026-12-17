import json
import subprocess
import sys
import unittest
from pathlib import Path

JUDGE = Path(__file__).resolve().parents[1] / 'skills/judge'


class Scoring(unittest.TestCase):
    def score(self, ratings, weights=(2, 1), candidates=None):
        return subprocess.run(
            [sys.executable, str(JUDGE / 'scripts/score.py')],
            input=json.dumps(dict(weights=weights, maximum=2, ratings=ratings,
                                  candidates=candidates or list(ratings))),
            text=True, capture_output=True,
        )

    def test_weighted_ballot(self):
        self.assertIn('scripts/score.py', (JUDGE / 'SKILL.md').read_text())
        result = self.score({'A': [1, 0], 'B': [1, 1], 'C': [2, 2]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'A': 2, 'B': 3, 'C': 6})

    def test_keep_tie(self):
        result = self.score({'A': [1, 0], 'B': [0, 2]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'A': 2, 'B': 2})

    def test_invalid_ballots_produce_no_partial_totals(self):
        for row in ([], [1], [1, 2, 0], [-1, 2], [3, 1], [True, 1], ['2', 1]):
            with self.subTest(row=row):
                result = self.score({'A': [2, 2], 'B': row})
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')
                self.assertIn('B', result.stderr)

    def test_reject_missing_or_unexpected_candidate(self):
        for ratings in ({'A': [1, 2]}, {'A': [1, 2], 'C': [2, 2]}):
            with self.subTest(ratings=ratings):
                result = self.score(ratings, candidates=['A', 'B'])
                self.assertEqual(result.returncode, 1)
                self.assertIn('candidate', result.stderr)
                self.assertEqual(result.stdout, '')
