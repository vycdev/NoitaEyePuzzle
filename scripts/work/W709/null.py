"""W709 null: 199 random head permutations of D9 and D (slots 0..73 except those holding 66 and 5).

usage: python -I null.py <part> <nparts>; writes null_<part>.json
"""
import json
import random
import statistics
import sys
import time

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from w709lib import WORK, CHARTS, KEYWORDS, load_wires, decks
from fastdec import render, first_fail, selectors, score

part, nparts = int(sys.argv[1]), int(sys.argv[2])
wires = load_wires()
DK = decks()
rng = random.Random(709)
reps = []
for r in range(199):
    pair = {}
    for name in ("D9", "D"):
        B = list(DK[name])
        idx = [i for i in range(74) if B[i] not in (66, 5)]
        cards = [B[i] for i in idx]
        rng.shuffle(cards)
        for i, c in zip(idx, cards):
            B[i] = c
        assert B[74:] == list(DK[name][74:]) and B.index(66) == DK[name].index(66) and B.index(5) == DK[name].index(5)
        pair[name] = tuple(B)
    reps.append(pair)
t0 = time.time()
res = []
for r in range(part, 199, nparts):
    best_prefix, best_mean, best_panel = 0, -99.0, -99.0
    for deck in ("D9", "D"):
        B = reps[r][deck]
        for start in (1, 3):
            for lang in (0, 1):
                for chart in CHARTS:
                    for word in KEYWORDS:
                        for fb in ("rank", "book"):
                            R = [render(B, start, lang, chart, word, fb, w[start:]) for w in wires]
                            sc = [score(lang, x[0][16 - start:]) for x in R]
                            best_mean = max(best_mean, statistics.mean(sc))
                            best_panel = max(best_panel, max(sc))
                            for sel, stop in selectors(deck):
                                best_prefix = max(best_prefix, max(first_fail(sel, stop, word, x[1], x[2]) for x in R))
    res.append(dict(rep=r, longest=best_prefix, max_mean=round(best_mean, 4), max_panel=round(best_panel, 4)))
    print(r, res[-1], round(time.time() - t0, 1), flush=True)
(WORK / f"null_{part}.json").write_text(json.dumps(res))
