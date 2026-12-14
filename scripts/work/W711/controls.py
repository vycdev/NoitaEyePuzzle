"""W711 controls: tiny-deck brute force vs both searches; planted EN/FI encodings on D9/D82/D83, both laws, both frames.

Usage: python controls.py tiny | plants
"""
import json
import random
import sys
import time
from itertools import combinations

import numpy as np

import w711indep as IND
from w711lib import R, G, P, decks, load_eyes, events, states, encode, decode, always_dp
from w711fast import Exact, Intervals, dp_partitions
from plants import make_plant, EN, FI

OUT = {}


def brute(deck, s0, evc, law, k):
    """Enumerate every partition of len(deck) slots into k contiguous pools; count those reproducing all events."""
    N = len(deck)
    cnt = 0
    for cuts in combinations(range(1, N), k - 1):
        bounds = [0] + list(cuts) + [N]
        pools = [(bounds[i], bounds[i + 1] - 1) for i in range(k)]
        owner = {}
        for i, (a, b) in enumerate(pools):
            for x in range(a, b + 1):
                owner[deck[x]] = i
        ok = True
        for ev in evc:
            s = s0
            for card, prev in ev:
                a, b = pools[owner[card]]
                lst = [deck[x] for x in range(a, b + 1) if deck[x] != prev]
                if law == "pause" and len(lst) == 1:
                    j = 0
                else:
                    s = G * s % P
                    j = R(len(lst), s)
                if lst[j] != card:
                    ok = False
                    break
            if not ok:
                break
        cnt += ok
    return cnt


def tiny_case(rng, N, k, law, planted, initprev):
    deck = list(range(N))
    rng.shuffle(deck)
    s0 = rng.randrange(1, P)
    npan = rng.choice([2, 3])
    lens = [rng.randrange(6, 16) for _ in range(npan)]
    evc = []
    if planted:
        cuts = sorted(rng.sample(range(1, N), k - 1))
        bounds = [0] + cuts + [N]
        pools = [(bounds[i], bounds[i + 1] - 1) for i in range(k)]
        for L in lens:
            s = s0
            prev = deck[0] if initprev else None
            ev = []
            for _ in range(L):
                while True:
                    a, b = pools[rng.randrange(k)]
                    lst = [deck[x] for x in range(a, b + 1) if deck[x] != prev]
                    if lst:
                        break
                if law == "pause" and len(lst) == 1:
                    j = 0
                else:
                    s = G * s % P
                    j = R(len(lst), s)
                ev.append((lst[j], prev))
                prev = lst[j]
            evc.append(ev)
    else:
        for L in lens:
            prev = deck[0] if initprev else None
            ev = []
            for _ in range(L):
                c = rng.choice([c for c in deck if c != prev])
                ev.append((c, prev))
                prev = c
            evc.append(ev)
    return deck, s0, evc


def tiny():
    rng = random.Random(711)
    rows = []
    mism = 0
    t = time.time()
    for case in range(240):
        N = rng.choice([8, 9, 10, 11, 12])
        k = rng.choice([2, 3, 4, 5])
        law = rng.choice(["pause", "always"])
        planted = case % 3 != 0
        initprev = rng.random() < 0.5
        deck, s0, evc = tiny_case(rng, N, k, law, planted, initprev)
        for tl in ("pause", "always"):
            bf = brute(deck, s0, evc, tl, k)
            pos = {c: i for i, c in enumerate(deck)}
            evp = [[(pos[c], -1 if p is None else pos[p]) for c, p in ev] for ev in evc]
            I = Intervals(N)
            st = states(s0, 40)
            ex = Exact(evp, st, tl, k, I).run().total
            ind = IND.IndepSearch(deck, s0, evc, tl, k).run().total
            if tl == "always":
                _, cnt = always_dp(evp, st, N)
                dpc = cnt[k]
            else:
                dpc = None
            ok = bf == ex == ind and (dpc is None or dpc == bf)
            mism += not ok
            rows.append([case, N, k, law, planted, initprev, tl, bf, ex, ind, dpc, ok])
    OUT["tiny"] = {"cases": len(rows), "mismatches": mism, "seconds": round(time.time() - t, 1),
                   "nonzero_brute": sum(r[7] > 0 for r in rows),
                   "planted_own_law_found": sum(1 for r in rows if r[4] and r[3] == r[6] and r[7] > 0),
                   "planted_own_law_cases": sum(1 for r in rows if r[4] and r[3] == r[6]),
                   "rows_head": rows[:12]}
    print(json.dumps(OUT["tiny"])[:600])


def plants(start=0):
    dk = decks()
    eyes = load_eyes()
    lengths = [len(r) for r in eyes]
    rng = random.Random(711)
    I = Intervals()
    res = []
    skipped = 0
    t0 = time.time()
    for lang, A in (("EN", 27), ("FI", 30), ("EN", 37)):
        for name in ("D9", "D82", "D83"):
            for law in ("pause", "always"):
                frame = rng.choice(["c1", "c3"]) if lang != "EN" or A != 27 else ("c1" if name != "D83" else "c3")
                B, s0 = dk[name]
                pl = make_plant(rng, lang, A, B, s0, law, frame, lengths)
                if len(res) + skipped < start:
                    skipped += 1
                    continue
                # framing/re-encryption check
                seqs, ok = decode(B, pl["pools"], pl["cipher"], s0, law, frame)
                assert ok
                assert [[pl["order"][q] for q in sq] for sq in seqs] == [list(r) for r in pl["text"]]
                evp = events(pl["cipher"], B, frame)
                st = states(s0, 200)
                row = {"lang": lang, "A": A, "deck": name, "law": law, "frame": frame}
                sizes = [b - a + 1 for a, b in pl["pools"]]
                row["singletons"] = sizes.count(1)
                row["two_pools"] = sizes.count(2)
                # count actual pauses in the plant
                pz = 0
                for r in pl["cipher"]:
                    prev = 5 if frame == "c3" else None
                    for c in r[(3 if frame == "c3" else 1):]:
                        pos = B.index(c)
                        a, b = next(pp for pp in pl["pools"] if pp[0] <= pos <= pp[1])
                        lst = [B[i] for i in range(a, b + 1) if B[i] != prev]
                        pz += len(lst) == 1
                        prev = c
                row["single_choice_events"] = pz
                for tl in ("pause", "always"):
                    t = time.time()
                    S = Exact(evp, st, tl, A, I, keep=50).run()
                    pid = [int(I.id[a, b]) for a, b in pl["pools"]]
                    found = any(all(al[i] for i in pid) for al in S.survivor_alive)
                    row[tl] = {"nodes": S.nodes, "capped": S.capped, "survivors": S.total, "planted_found": found,
                               "s": round(time.time() - t, 1)}
                if law == "always":
                    _, cnt = always_dp(evp, st)
                    row["always_dp"] = cnt[A]
                res.append(row)
                print(json.dumps(row), flush=True)
    OUT["plants"] = res
    own_ok = sum(r[r["law"]]["planted_found"] for r in res)
    other = "always"
    cross_rej = sum(r["always" if r["law"] == "pause" else "pause"]["survivors"] == 0 for r in res)
    OUT["plants_summary"] = {"plants": len(res), "planted_found_own_law": own_ok, "other_law_rejected": cross_rej,
                             "seconds": round(time.time() - t0, 1)}
    print(OUT["plants_summary"])


def recheck():
    """Regenerate the same plants (same Random(711) stream) and redo the always-law test with exact membership."""
    dk = decks()
    lengths = [len(r) for r in load_eyes()]
    rng = random.Random(711)
    I = Intervals()
    res = []
    for lang, A in (("EN", 27), ("FI", 30), ("EN", 37)):
        for name in ("D9", "D82", "D83"):
            for law in ("pause", "always"):
                frame = rng.choice(["c1", "c3"]) if lang != "EN" or A != 27 else ("c1" if name != "D83" else "c3")
                B, s0 = dk[name]
                pl = make_plant(rng, lang, A, B, s0, law, frame, lengths)
                evp = events(pl["cipher"], B, frame)
                st = states(s0, 200)
                S = Exact(evp, st, "always", A, I, keep=50).run()
                pid = [int(I.id[a, b]) for a, b in pl["pools"]]
                found = any(all(al[i] for i in pid) for al in S.survivor_alive)
                res.append({"lang": lang, "A": A, "deck": name, "law": law, "frame": frame,
                            "always_survivors": S.total, "always_planted_member": found})
                print(json.dumps(res[-1]), flush=True)
    OUT["recheck_always"] = res


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "plants" and len(sys.argv) > 2:
        plants(int(sys.argv[2]))
        what = "plants_from" + sys.argv[2]
    else:
        {"tiny": tiny, "plants": plants, "recheck": recheck}[what]()
    json.dump(OUT, open(f"controls_{what}.json", "w"), indent=1)
