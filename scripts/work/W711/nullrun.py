"""W711 descriptive null: relabel the 83 symbols of all nine panels by one random permutation (keeps the openings,
splits, rejoins and no-double structure; breaks any tie to B), keep c0 and the 66,5 header fixed, and record how far
the exact search gets (deepest lockstep event) and whether anything survives.  Descriptive only.

Usage: python nullrun.py <reps>
"""
import json
import random
import sys
import time

from w711lib import decks, load_eyes, events, states, always_dp
from w711fast import Exact, Intervals


def relabel(rows, rng):
    fixed = {66: 66, 5: 5}
    others = [c for c in range(83) if c not in fixed]
    perm = others[:]
    rng.shuffle(perm)
    mp = dict(zip(others, perm))
    mp.update(fixed)
    return [[r[0]] + [mp[c] for c in r[1:]] for r in rows]


def main(reps):
    dk = decks()
    rows = load_eyes()
    I = Intervals()
    rng = random.Random(711)
    out = []
    for rep in range(reps):
        rr = relabel(rows, rng)
        for name in ("D9", "D82"):
            B, s0 = dk[name]
            st = states(s0, 200)
            for frame in ("c1", "c3"):
                evp = events(rr, B, frame)
                _, cnt = always_dp(evp, st)
                for A in (27, 37):
                    t = time.time()
                    S = Exact(evp, st, "pause", A, I).run()
                    rec = {"rep": rep, "deck": name, "frame": frame, "A": A, "nodes": S.nodes, "capped": S.capped,
                           "survivors": S.total, "deepest_pos": S.maxpos, "always_dp": cnt[A],
                           "s": round(time.time() - t, 2)}
                    out.append(rec)
                    print(json.dumps(rec), flush=True)
    json.dump(out, open("null_relabel.json", "w"), indent=0)


if __name__ == "__main__":
    main(int(sys.argv[1]))
