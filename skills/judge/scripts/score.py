"""Compute one judge's weighted totals from a coordinator-supplied JSON record."""

import json
import sys


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate key {key!r}')
        result[key] = value
    return result


def score(record):
    if not isinstance(record, dict):
        raise ValueError('expected a JSON object')
    weights = record.get('weights')
    maximum = record.get('maximum')
    candidates = record.get('candidates')
    ratings = record.get('ratings')
    if not isinstance(weights, list) or not weights or any(
        type(w) is not int or w <= 0 for w in weights
    ):
        raise ValueError('weights must be positive integers')
    if type(maximum) is not int or maximum <= 0:
        raise ValueError('maximum must be a positive integer')
    if not isinstance(ratings, dict) or not ratings:
        raise ValueError('missing ratings')
    if (not isinstance(candidates, list) or len(candidates) != len(ratings)
            or not all(isinstance(key, str) for key in candidates)
            or set(candidates) != set(ratings)):
        raise ValueError('ratings must match the pinned candidates exactly')

    totals = {}
    for label, row in ratings.items():
        if not label.strip() or not isinstance(row, list) or len(row) != len(weights):
            raise ValueError(f'expected a label and {len(weights)} scores for {label!r}')
        if any(type(value) is not int or not 0 <= value <= maximum for value in row):
            raise ValueError(f'expected integers from 0 to {maximum} for {label!r}')
        totals[label] = sum(value * weight for value, weight in zip(row, weights))
    return totals


if __name__ == '__main__':
    try:
        print(json.dumps(score(json.load(sys.stdin, object_pairs_hook=unique_keys))))
    except ValueError as error:
        sys.exit(f'Invalid ballot: {error}')
