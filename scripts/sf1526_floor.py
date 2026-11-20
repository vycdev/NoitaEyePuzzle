"""Readability features and floor-only adapters for the frozen puzzle selector."""
from functools import cache
import mmap
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from ag1502_select import choose
from lb1394_common import FLOOR
from lf1458_grade import select as frozen_primary
from lr1434_score import Model
from rv1454_grade import GUARDS, gram_score


FEATURES = (
    "mean4", "mean5", "mean4_mean5", "mean5_worst", "mean5_space",
    "mean5_low_quarter", "winsorized5", "mean5_end",
)


@cache
def model(asset_dir, language, prefix, lengths):
    crib = [[0] * known + [None] * (size - known)
            for known, size in zip(prefix, lengths, strict=True)]
    return Model(SimpleNamespace(crib=crib, lm=asset_dir / f"lm_{language}.bin",
                                 source_model=asset_dir / f"S_{language}.bin"))


def framing(case):
    prefix = tuple(line.count(None) for line in case.crib)
    lengths = tuple(map(len, case.crib))
    prefixes = tuple(n - k for n, k in zip(lengths, prefix, strict=True))
    assert all(line.index(None) == n for line, n in zip(case.crib, prefixes, strict=True))
    return prefixes, lengths


def features(text, prefix, lengths, asset_dir, language):
    scorer = model(asset_dir, language, prefix, lengths)
    work4, work5, spaces, ends, body5 = [], [], [], [], []
    start = 0
    for known, size in zip(prefix, lengths, strict=True):
        line = text[start:start + size]
        start += size
        four = scorer.terms(line, 4)[known:]
        five = scorer.terms(line, 5)[known:]
        work4.extend(four)
        work5.extend(five)
        body5.append(sum(five) / len(five))
        spaces.extend(value for i, value in enumerate(five, known)
                      if 26 in line[i - 4:i + 1])
        ends.extend(five[len(five) * 3 // 4:])
    assert start == len(text)
    ordered = sorted(work5)
    low_quarter = ordered[:max(1, len(ordered) // 4)]
    trim = len(ordered) // 10
    mean4, mean5 = sum(work4) / len(work4), sum(work5) / len(work5)
    def blend(values):
        return .75 * mean5 + .25 * (sum(values) / len(values) if values else mean5)
    return (
        mean4, mean5, (mean4 + mean5) / 2, blend((min(body5),)), blend(spaces),
        blend(low_quarter), (ordered[trim] * trim + sum(ordered[trim:])) / len(ordered),
        blend(ends),
    )


def c1_quality(text, case, assets, language):
    packet = dict(crib=[[-1 if x is None else x for x in row] for row in case.crib])
    with (assets / f"lm_{language}.bin").open("rb") as f:
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as table:
            return gram_score(text, packet, table, 4)


def select(pool, fallback, predicate, *, old_guard=None):
    """Feed the chosen floor to the existing ranked shortlist and fallback."""
    if not pool:
        return None, "abstain"
    ordered = sorted(pool, key=lambda row: (-row["S"], row["rank"]))[:20]

    def adapt(row, primary=False):
        score = FLOOR if predicate(row) else -float("inf")
        return dict(row, original=row, old4=score,
                    worst=old_guard(row) if primary and old_guard else 0.0)

    primary = frozen_primary([adapt(row, True) for row in ordered], 0.0)
    if not primary[0] and fallback:
        primary = choose("shared", tuple([adapt(row) for row in arm] for arm in fallback), primary)
    pick, rule = primary
    return (pick["original"] if pick else None), rule
