"""Independently recount the four conditional reader-site ranks."""

from collections import Counter, defaultdict
from itertools import combinations
from math import isclose, log

from ft1578_runtime import read
from jl1778_data import OUT, PILOT, WORK


def recount(packet, readers, letter):
    observations = {}
    for letters, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        history = ()
        for x, glyph in zip(letters, glyphs, strict=True):
            assert observations.setdefault((history, x), glyph) == glyph
            history += (x,)

    existing = {site for x, site in enumerate(readers) if x != letter}
    legal = {site for site in range(83) if existing.isdisjoint({site, (site - 1) % 83, (site + 1) % 83})}
    hard = Counter()
    soft = defaultdict(float)
    for ((left, x), g), ((right, y), z) in combinations(observations.items(), 2):
        if x == y or letter not in (x, y):
            continue
        if y == letter:
            left, right, x, y = right, left, y, x
        shared = 0
        for a, b in zip(left, right):
            if a != b:
                break
            shared += 1
        h = sum(value != 0 for value in left[shared:] + right[shared:])
        if h > 64:
            continue
        align = (readers[y] + len(right) - len(left)) % 83
        equal = g == z
        if h == 0:
            for site in legal:
                hard[site] += (align == site) != equal
        elif align in legal:
            survive = (79 / 83) ** h
            aligned = survive + (1 - survive) / 83
            unaligned = (1 - survive) / 83
            soft[align] -= log(aligned / unaligned if equal else (1 - aligned) / (1 - unaligned))
    return {site: (hard[site], soft[site]) for site in legal}


def audit():
    saved = read(OUT / "PILOT_RANKS.json")
    counts = {}
    for tag in PILOT:
        packet = read(WORK / "inputs" / f"{tag}.infer.json")
        sites = read(WORK / "inputs" / f"{tag}.truth.json")["sites"]
        counts[tag] = 0
        for test in saved[tag]["tests"]:
            letter = test["letter"]
            # The domain does not use the replaced reader's original site.
            readers = [site if x != letter else -1 for x, site in enumerate(sites)]
            rows = recount(packet, readers, letter)
            assert set(rows) == {site for _, _, site in test["scores"]}
            for hard, soft, site in test["scores"]:
                other = rows[site]
                assert hard == other[0] and isclose(soft, other[1], rel_tol=1e-10, abs_tol=1e-9)
            counts[tag] += len(rows)
    return counts


if __name__ == "__main__":
    print(audit())
