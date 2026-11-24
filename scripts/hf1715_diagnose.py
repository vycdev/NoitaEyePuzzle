"""Opened-only full-menu rank audit. The solve worker never imports this file."""
from pathlib import Path
import sys

import numpy as np

from ft1578_runtime import read, write
from ms1705_worker import restrict
from ss1686_moves import prefix_hits
import wt1694_solver as original


def diagnose(packet, truth, native, output, starts):
    restrict(packet, truth, native, output, output.with_suffix(".json.tmp"), *starts,
             *(path.with_suffix(".npz") for path in starts))
    case = original.stock.load_case(packet)
    data, answer = read(packet), read(truth)
    original.BINARY = native
    ranker = original.NativeRanking()
    rows = []
    for index, path in enumerate(starts):
        candidate = read(path)
        with np.load(path.with_suffix(".npz"), allow_pickle=False) as bank:
            ranks, counts = ranker.rows(case, bank["moves"], mode=2, target=answer["T"])
        wrong = [x for x, pair in enumerate(zip(candidate["T"], answer["T"], strict=True))
                 if pair[0] != pair[1]]
        assert counts == candidate["menu_counts"]
        assert wrong == [x for x, rank in enumerate(ranks) if rank != 1]
        hits = prefix_hits(data, candidate)
        assert hits == candidate["prefix_hits"]
        rows.append(dict(index=index, supplied_hits=hits, wrong_rows=wrong,
                         planted_ranks=ranks, wrong_outside_128=sum(ranks[x] > 128 for x in wrong),
                         reset_names_correct=sum(a == b for a, b in zip(candidate["q"], answer["q"], strict=True))))
    write(output, dict(status="PASS", supplied=sum(x is not None for row in data["crib"] for x in row),
                       starts=rows))


if __name__ == "__main__":
    packet, truth, native, output, *starts = map(Path, sys.argv[1:])
    diagnose(packet, truth, native, output, starts)
