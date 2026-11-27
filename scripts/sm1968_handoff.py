"""Stream retained Noita schedules and forced equalities in published 1967 rank order."""

import argparse
import json
from pathlib import Path

from os1967_filter import Census, members
from sm1968_portfolio import Checker, equalities, ranked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth', type=int, choices=(12, 18, 24))
    parser.add_argument('prior', choices=('EN12', 'FI12', 'FI16'))
    parser.add_argument('--handoff', type=Path, required=True,
                        help='Path to a completed step 1968 handoff')
    parser.add_argument('--start', type=int, default=1, help='First rank in the step 1967 order')
    parser.add_argument('--limit', type=int, default=10, help='Maximum number of retained schedules to emit')
    args = parser.parse_args()
    if args.start < 1 or args.limit < 0:
        parser.error('start must be positive and limit nonnegative')
    packet = json.loads(args.handoff.read_text())
    trial = next(r for r in packet['results'] if (r['k'], r['arm']) == (args.depth, args.prior))
    if trial['status'] != 'DONE':
        parser.error('The census did not finish for this depth and prior')
    root = Path(__file__).resolve().parents[1]
    library = root / 'results/spacemove_1968_20261128/generated/sm1968.dylib'
    prefix = packet['top_n'][str(args.depth)][args.prior]
    panel = [row[:args.depth] for row in packet['canonical_openings']]
    census = Census(panel, packet['prior'][args.prior]['costs'], lambda: None)
    check = Checker(library).panel(panel)
    stop = trial['survivors_1967']
    emitted = 0

    def emit(rank, score, masks, checked):
        print(json.dumps(dict(original_rank=rank, prior_cost=score, checked=checked,
                              spaces=[list(members(m)) for m in masks],
                              cross_body_letter_equalities=equalities(panel, masks, checked))))

    try:
        if not args.limit:
            return
        if args.start <= prefix:
            for rank, (score, masks) in enumerate(ranked(census, min(prefix, stop), lambda: None), 1):
                if rank < args.start or check(masks):
                    continue
                emit(rank, score, masks, True)
                emitted += 1
                if emitted == args.limit:
                    return
        first = max(args.start, prefix + 1)
        for rank in range(first, min(first + args.limit - emitted, stop + 1)):
            emit(rank, *census.unrank(rank), False)
    finally:
        census.clear()


if __name__ == '__main__':
    main()
