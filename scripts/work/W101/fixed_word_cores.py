#!/usr/bin/env python3
"""Locate the two core word pairs with no name or anchor constraints."""

import json
import random
import string
import time
from collections import Counter
from itertools import combinations

from crib_screen import ROOT, read_eyes
from word_seams import signature

CORES = (("CARTA", "AUFERSIONIS"), ("CONFITEOR", "TIBI"))
RESULT = ROOT / "results/work/W101/fixed_word_cores.json"


def at(words, start, gap, body):
    middle = start + len(words[0]) + gap
    signals = []
    for word, offset in zip(words, (start, middle)):
        glyphs = body[offset:offset + len(word)]
        exact = signature(word) == signature(glyphs)
        assert exact == all((word[i] == word[j]) == (glyphs[i] == glyphs[j])
                            for i, j in combinations(range(len(word)), 2))
        signals.append(exact)
    return tuple(signals)


def controls():
    rows = []
    for formula, words in enumerate(CORES):
        for gap in (0, 1):
            seed = 1019300 + 2 * formula + gap
            rng = random.Random(seed)
            charts = [dict(zip(string.ascii_uppercase, rng.sample(range(83), 26))) for _ in words]
            body = [rng.randrange(83) for _ in range(42)]
            start = 3
            second = start + len(words[0]) + gap
            for word, chart, offset in zip(words, charts, (start, second)):
                body[offset:offset + len(word)] = [chart[ch] for ch in word]
            assert at(words, start, gap, body) == (True, True)
            letter = next(ch for ch in words[1] if words[1].count(ch) > 1)
            offset = second + words[1].rindex(letter)
            body[offset] = min(set(range(83)) - set(charts[1].values()))
            assert at(words, start, gap, body) == (True, False)
            rows.append({"seed": seed, "words": words, "gap": gap, "changed_body_offset": offset})
    return rows


def main():
    begin = time.perf_counter()
    plants = controls()
    _, physical, hashes = read_eyes()
    summary = []
    for words in CORES:
        for gap in (0, 1):
            counts = Counter()
            positions = {"first": [], "second": [], "both": []}
            for label, body in physical.items():
                for start in range(len(body) - sum(map(len, words)) - gap + 1):
                    a, b = at(words, start, gap, body)
                    counts["total"] += 1
                    for kind, exact in (("first", a), ("second", b), ("both", a and b)):
                        counts[kind] += exact
                        if exact:
                            positions[kind].append((label, start))
            summary.append({"words": words, "gap": gap, "counts": counts, "matches": positions})
    payload = {"inputs_sha256": hashes, "controls": plants, "eye": summary, "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"eye": [row["counts"] for row in summary], "seconds": payload["seconds"]}))


if __name__ == "__main__":
    main()
