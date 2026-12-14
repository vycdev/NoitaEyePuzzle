"""W711 eye run: 36 cells (deck/stop x frame x A x law), primary exact search + independent replay.

Usage: python eyerun.py [primary|indep|both]
"""
import json
import sys
import time
from collections import Counter

import w711indep as IND
from w711lib import decks, load_eyes, events, states, always_dp, decode, encode
from w711fast import Exact, Intervals, dp_partitions
from plants import EN, FI

DECKS = ("D9", "D82", "D83")
FRAMES = ("c1", "c3")
AS = (27, 30, 37)
LAWS = ("pause", "always")
ORDER_INDEP = "lockrev"


def depth(sched, pos):
    if pos >= len(sched):
        return "all"
    m, k = sched[pos]
    return [m, k]


def done_cells(logs):
    done = set()
    for lg in logs:
        try:
            for line in open(lg):
                if line.startswith("{"):
                    c = json.loads(line)
                    done.add((c["deck"], c["frame"], c["A"], c["law"]))
        except FileNotFoundError:
            pass
    return done


def main(which, skip_logs=(), only_law=None, decks_sel=DECKS):
    done = done_cells(skip_logs)
    dk = decks()
    rows = load_eyes()
    I = Intervals()
    out = {"cells": []}
    for name in decks_sel:
        B, s0 = dk[name]
        st = states(s0, 200)
        for frame in FRAMES:
            evp = events(rows, B, frame)
            evc = IND.panel_events(rows, frame)
            # always-law boundary recursion: counts for every pool count at once
            _, cnt = always_dp(evp, st)
            nz = {k: str(v) for k, v in enumerate(cnt) if v}
            out.setdefault("always_dp_nonzero_pool_counts", {})[f"{name}/{frame}"] = nz
            for A in AS:
                for law in LAWS:
                    if (name, frame, A, law) in done or (only_law and law != only_law):
                        continue
                    cell = {"deck": name, "frame": frame, "A": A, "law": law}
                    if which in ("primary", "both"):
                        t = time.time()
                        S = Exact(evp, st, law, A, I, keep=50).run()
                        cell["primary"] = {"nodes": S.nodes, "capped": S.capped, "survivors": S.total,
                                           "leaves": S.leaves, "deepest_lockstep": depth(S.sched, S.maxpos),
                                           "deepest_pos": S.maxpos, "events": len(S.sched),
                                           "s": round(time.time() - t, 2)}
                        if law == "always":
                            cell["primary"]["dp"] = cnt[A]
                        if S.total:
                            parts = [p for al in S.survivor_alive for p in dp_partitions(al, I, A, limit=100)]
                            cell["survivor_partitions"] = parts[:100]
                    if which in ("indep", "both"):
                        t = time.time()
                        J = IND.IndepSearch(B, s0, evc, law, A, order=ORDER_INDEP).run()
                        cell["indep"] = {"nodes": J.nodes, "capped": J.capped, "survivors": J.total,
                                         "leaves": J.leaves, "s": round(time.time() - t, 2)}
                    out["cells"].append(cell)
                    print(json.dumps({k: v for k, v in cell.items() if k != "survivor_partitions"}), flush=True)
    json.dump(out, open(f"eye_{which}_{len(done)}_{only_law}_{'-'.join(decks_sel)}.json", "w"), indent=1)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("which")
    ap.add_argument("--skip", nargs="*", default=[])
    ap.add_argument("--law", default=None)
    ap.add_argument("--decks", nargs="*", default=list(DECKS))
    ap.add_argument("--A", nargs="*", type=int, default=list(AS))
    ap.add_argument("--frames", nargs="*", default=list(FRAMES))
    g = ap.parse_args()
    AS = tuple(g.A)
    FRAMES = tuple(g.frames)
    main(g.which, g.skip, g.law, tuple(g.decks))
