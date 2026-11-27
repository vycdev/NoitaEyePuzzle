"""Materialize ranked Noita opening schedules from the compact handoff, without reading the Eye CSV."""

import argparse
import json
from pathlib import Path

from os1967_filter import Census, forced_equalities, members


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('k', type=int, choices=(12, 18, 24))
    parser.add_argument('arm', choices=('EN12', 'FI12', 'FI16'))
    parser.add_argument('--start', type=int, default=1)
    parser.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    if args.start < 1 or args.limit < 0:
        parser.error('--start must be positive and --limit nonnegative')
    root = Path(__file__).resolve().parents[1]
    path = root / 'results/opensched_1967_20261128/HANDOFF.json'
    handoff = json.loads(path.read_text())
    glyphs = [row[:args.k] for row in handoff['canonical_openings']]
    census = Census(glyphs, handoff['rankings'][args.arm], lambda: None)
    result = next(r for r in handoff['census'] if (r['k'], r['arm']) == (args.k, args.arm))
    if result['status'] != 'DONE':
        parser.error('The frozen count for this arm did not complete')
    for rank in range(args.start, min(args.start + args.limit, result['survivors'] + 1)):
        score, masks = census.unrank(rank)
        print(json.dumps(dict(rank=rank, score=score,
                              spaces=[list(members(m)) for m in masks],
                              cross_body_letter_equalities=forced_equalities(glyphs, masks))))


if __name__ == '__main__':
    main()
