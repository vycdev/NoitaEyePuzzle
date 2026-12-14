"""W767 main simulation. Usage: python -I run.py <srcdir> <part 0|1|all> <N> <out.json> [deck=D|randomI]

Per (law, cell, k): N accepted trials (main), plus 300 calibration trials (separate seed).
deck=randomI (I = 0..7) runs the random-deck packet I: D[0:74] permuted by Random(7670) (I-th draw), used as start
deck and as D key material, D-based cells only, no calibration.
"""
import json
import os
import random
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import w767lib as L  # noqa: E402

SRC, PART, N, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
DECK = sys.argv[5] if len(sys.argv) > 5 else "D"
G = L.init(SRC)
NCAL = 300
CAP = 200000


def random_decks():
    rng = random.Random(7670)
    out = []
    for _ in range(8):
        head = list(G["D"][:74])
        rng.shuffle(head)
        out.append(head + list(G["D"][74:]))
    return out


def cells_for(law):
    frames = ("c1", "c3") if law.startswith("M:") else ("c1",)
    bases = ("D", "D9") if DECK == "D" else ("R",)
    return [(b, lang, f) for b in bases for lang in ("en", "fi") for f in frames]


ALL = L.LAWS + L.CONTROLS
# deterministic cell index over the full menu (same in every part)
CELL_INDEX = {}
_i = 0
for law in ALL:
    for c in [(b, lang, f) for b in ("D", "D9") for lang in ("en", "fi")
              for f in (("c1", "c3") if law.startswith("M:") else ("c1",))]:
        CELL_INDEX[(law, c)] = _i
        _i += 1

# split into two parts of similar cost (RT/RTH/U0 Finnish are the slow ones)
PART0 = ["W679:U0", "RT", "W679:U1", "W679:U2", "W679:U3", "W679:U4", "W679:U5", "W679:U6", "W679:U7", "W679:U8",
         "W679:U9", "M:U0", "M:U1", "SD0"]
PART1 = [x for x in ALL if x not in PART0]


def run_cell(law, cell, k, n, seed, keep_tuples):
    base_name, lang, frame = cell
    text, al = G["text"][lang]
    A = len(al)
    if base_name == "D":
        base, Dk = G["D"], G["D"]
    elif base_name == "D9":
        base, Dk = G["D9"], G["D"]
    else:
        base, Dk = G["RDECK"], G["RDECK"]
    ctx = L.make_ctx(Dk)
    ctx["pos"] = {c: i for i, c in enumerate(base)}
    rng = random.Random(seed)
    acc = att = 0
    hist = {Q: Counter() for Q in L.QS}
    run13 = merged = moved_n = moved_sum = 0
    moved_hist = Counter()
    m18h = Counter()
    firstdiff = 0
    tuples = []
    while acc < n and att < CAP:
        att += 1
        rec, _ = L.one_trial(law, A, rng, text, base, Dk, ctx, frame, k)
        if rec is None:
            continue
        acc += 1
        for Q in L.QS:
            hist[Q][rec["X"][Q] if rec["X"][Q] is not None else "cens"] += 1
        run13 += rec["run13"]
        firstdiff += rec["first_differs"]
        if rec["moved"] is not None:
            moved_n += 1
            moved_sum += rec["moved"]
            moved_hist[rec["moved"]] += 1
            merged += rec["merged"]
        if rec["m18"] is not None:
            m18h[rec["m18"]] += 1
        if keep_tuples:
            tuples.append([rec["X"][3], rec["X"][4], rec["X"][13], rec["m18"]])
    return dict(n=acc, attempts=att, hist={Q: dict(hist[Q]) for Q in L.QS}, run13=run13, merged=merged,
                moved_n=moved_n, moved_mean=(moved_sum / moved_n if moved_n else None),
                moved_hist=dict(moved_hist), m18_hist=dict(m18h), first_differs=firstdiff,
                tuples=tuples if keep_tuples else None)


def main():
    t0 = time.time()
    if DECK.startswith("random"):
        G["RDECK"] = random_decks()[int(DECK[6:])]
    laws = ALL if PART == "all" else (PART0 if PART == "0" else PART1)
    rows = []
    for law in laws:
        for cell in cells_for(law):
            ci = CELL_INDEX[(law, cell if DECK == "D" else ("D",) + cell[1:])]
            for k in (1, 2, 3, 4):
                if DECK == "D":
                    seed = 767000 + 10 * ci + k
                else:
                    seed = 768000 + 1000 * int(DECK[6:]) + 10 * ci + k
                keep = law in ("SD0", "RT")
                main_r = run_cell(law, cell, k, N, seed, keep)
                row = dict(law=law, base=cell[0], lang=cell[1], frame=cell[2], k=k, cell_index=ci, seed=seed,
                           main=main_r)
                if DECK == "D":
                    row["calib"] = run_cell(law, cell, k, NCAL, 7675000 + 10 * ci + k, True)
                rows.append(row)
        print(law, round(time.time() - t0, 1), flush=True)
    json.dump(dict(deck=DECK, part=PART, N=N, rows=rows, seconds=round(time.time() - t0, 1)),
              open(OUT, "w"))


if __name__ == "__main__":
    main()
