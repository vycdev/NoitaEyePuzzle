"""Fit roles from six word-free tapes and test consecutive candidate pair sites."""

import json
from math import comb
import time

from balance import BULK, HEADER, persist, select


def scan(tape, first, last):
    union = first | last
    sites = [(index, label) for index, label in enumerate(tape) if index >= HEADER and label in union]
    kept = []
    skipped = []
    for (i, a), (j, b) in zip(sites[::2], sites[1::2]):
        pair = [i, j, a, b]
        if j - i in (2, 3, 4) and (a in first) != (b in first):
            kept.append(pair)
        else:
            skipped.append(pair)
    unpaired = sites[-1] if len(sites) % 2 else None
    return kept, skipped, unpaired


def ordinal_case(tapes):
    roles, training_d, candidates = select([tape[HEADER:] for tape in tapes[:6]])
    first, last = map(set, roles)
    sites = [scan(tape, first, last) for tape in tapes[6:]]
    counts = [
        [sum(a in first and b in last for _, _, a, b in kept),
         sum(a in last and b in first for _, _, a, b in kept)]
        for kept, _, _ in sites
    ]
    n = sum(f + r for f, r in counts)
    forward = sum(f for f, _ in counts)
    rank = sum(comb(n, k) for k in range(forward, n + 1))
    return {
        "fit": roles, "training_d": training_d, "menu": candidates,
        "sites": sites, "counts": counts, "n": n, "tail": [rank, 1 << n],
        "call": n >= 5 and 20 * rank <= (1 << n),
    }


def main():
    start = time.monotonic()
    source = (BULK / "ordinal_tapes.json").read_bytes()
    batch = json.loads(source)
    scored = {ticket: ordinal_case(tapes) for ticket, tapes in batch.items()}
    digest = persist("ordinal", source, scored)
    print(f"{len(scored)} ordinal fits, {digest}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
