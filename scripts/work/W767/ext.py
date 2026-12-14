"""W767 post-hoc precision extension of the card-count check (written after the eye stage showed that N = 2,000
cannot reach the fixed .001 threshold: 0 events give a 99.5% bound of .00265).
Same statistic and event as fixed (X_3 <= 4 and M18 >= 13), base D, EN/FI, k = 1..4, N = 20,000 accepted trials.
Usage: python -I ext.py <srcdir> <law,law,...> <N> <out.json>"""
import json
import os
import random
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import w767lib as L  # noqa: E402

SRC, LAWS, N, OUT = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), sys.argv[4]
G = L.init(SRC)
M18EYE = 13


def main():
    t0 = time.time()
    rows = []
    for li, law in enumerate(LAWS):
        for lang in ("en", "fi"):
            text, al = G["text"][lang]
            A = len(al)
            base = Dk = G["D"]
            ctx = L.make_ctx(Dk)
            ctx["pos"] = {c: i for i, c in enumerate(base)}
            for k in (1, 2, 3, 4):
                seed = 769000 + 100 * L.LAWS.index(law) + 10 * (lang == "fi") + k
                rng = random.Random(seed)
                acc = att = ev = x3ok = 0
                mh = Counter()
                moved_max = 0
                while acc < N and att < 2000000:
                    att += 1
                    rec, _ = L.one_trial(law, A, rng, text, base, Dk, ctx, "c1", k)
                    if rec is None:
                        continue
                    acc += 1
                    if rec["m18"] is not None:
                        x3ok += 1
                        mh[rec["m18"]] += 1
                        ev += rec["m18"] >= M18EYE
                    moved_max = max(moved_max, rec["moved"] or 0)
                rows.append(dict(law=law, lang=lang, k=k, seed=seed, n=acc, attempts=att, x3_le4=x3ok, event=ev,
                                 bound=L.cp_upper(ev, acc), m18_hist=dict(mh), moved_max=moved_max))
                print(law, lang, k, acc, ev, round(time.time() - t0, 1), flush=True)
    json.dump(dict(N=N, m18_eye=M18EYE, rows=rows, seconds=round(time.time() - t0, 1)), open(OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
