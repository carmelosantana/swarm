"""Compute weighted totals for a single judge or a prototype panel from a coordinator-supplied JSON record."""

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


def prototype(record):
    if not isinstance(record, dict):
        raise ValueError('expected a JSON object')
    authors = record.get('authors')
    ballots = record.get('ballots')
    if (not isinstance(authors, dict) or len(authors) < 2
            or not all(isinstance(v, str) and v.strip() for v in authors.values())
            or len(set(authors.values())) != len(authors)):
        raise ValueError('expected one prototype per vendor and at least two vendors')
    if not isinstance(ballots, dict) or set(ballots) != set(authors.values()):
        raise ValueError('expected one ballot from every vendor')

    totals = dict.fromkeys(authors, 0)
    for vendor, ratings in ballots.items():
        peers = [label for label, author in authors.items() if author != vendor]
        points = score(dict(record, candidates=peers, ratings=ratings))
        for label, value in points.items():
            totals[label] += value
    best = max(totals.values())
    return {'totals': totals, 'leaders': [k for k in totals if totals[k] == best]}


if __name__ == '__main__':
    try:
        if sys.argv[1:] not in ([], ['--prototype']):
            sys.exit('usage: score.py [--prototype]')
        tally = prototype if sys.argv[1:] else score
        print(json.dumps(tally(json.load(sys.stdin, object_pairs_hook=unique_keys))))
    except ValueError as error:
        sys.exit(f'Invalid ballot: {error}')
