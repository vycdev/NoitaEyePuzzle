"""Stream unnamed Noita opening patterns from a complete ranked census."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

from nc1957_run import read
from op1975_model import ARMS, Sheet, awake
from os1967_filter import forced_equalities


def pattern_rows(pack, arm, start, limit, deadline):
    meta = read(pack / 'ranked.json')
    if meta['status'] != 'EXACT':
        raise ValueError('Streaming requires a complete census')
    total = meta['total']
    if not 1 <= start <= total or limit is not None and limit < 0:
        raise ValueError('Requested rank range is outside the portfolio')
    sheet = Sheet(meta['glyphs'], meta['priors'], lambda: None,
                  deck=meta['deck'], alphabet=meta['alphabet'])
    index = pack / f'index.{ARMS.index(arm)}'
    skip = start - 1
    rank = start
    remaining = total - skip if limit is None else min(total - skip, limit)
    for cost, letters, classes, count, first, schedules in meta['bins'][arm]:
        if not remaining:
            break
        if skip >= count:
            skip -= count
            continue
        available = count - skip
        while remaining and available:
            size = min(available, remaining, (1 << 64) - 1)
            for values in sheet.stream_rows(pack / 'sheet.wire', index, first,
                                            schedules, classes, skip, size, deadline):
                rows = [[values[node] for node in cells] for cells in sheet.cells]
                masks = [sum(1 << t for t, symbol in enumerate(row) if symbol < 0)
                         for row in rows]
                by_symbol = defaultdict(list)
                for i, row in enumerate(rows):
                    for t, symbol in enumerate(row):
                        by_symbol[symbol].append((i, t))
                cross_body_classes = {symbol: cells for symbol, cells in by_symbol.items()
                                      if cells[0][0] != cells[-1][0]}
                yield dict(rank=rank, pattern=rows, cost=cost, letter_nodes=letters,
                           classes=classes, forced_cross_body_equalities=
                           forced_equalities(sheet.glyphs, masks),
                           guessed_cross_body_classes=cross_body_classes)
                rank += 1
            available -= size
            remaining -= size
            skip += size
        skip = 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pack', type=Path)
    parser.add_argument('arm', choices=ARMS)
    parser.add_argument('--start', type=int, default=1)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--awake-seconds', type=float, default=600)
    args = parser.parse_args()
    for row in pattern_rows(args.pack, args.arm, args.start, args.limit,
                            awake() + args.awake_seconds):
        print(json.dumps(row, separators=(',', ':')), flush=True)


if __name__ == '__main__':
    main()
