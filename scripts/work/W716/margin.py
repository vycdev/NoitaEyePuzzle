"""W716 margin statistic (context only, not part of the decision rule): smallest union of required ranks over all
common primers, per (machine, L), by implementation A at increasing limits, 1,000,000-extension cap per limit.
Exact value when a limit is FEASIBLE after REJECT at limit - 1; otherwise a lower bound.
Usage: python margin.py [deckset]   deckset = eyes (default) or ctrl<k> (head-shuffled control deck k, Random(716+k))
"""
import json
import random
import sys
import time

from w701lib import load_messages, payload, shuffle, start_deck, y_stream
from w716lib import options_direct, pick_fix, popcount, pres_to_int_masks, search_A, translation_symmetric

which = sys.argv[1] if len(sys.argv) > 1 else "eyes"
Ls = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [1, 2, 3, 5, 8, 13, 21, 30, 41]
budget = float(sys.argv[3]) if len(sys.argv) > 3 else 1200.0
walk_from = int(sys.argv[4]) if len(sys.argv) > 4 else None   # walk mode: limits walk_from, walk_from+1, ... upward
t0 = time.time()
msgs = load_messages("messages.json")
D9, _ = shuffle(9)
D, _ = shuffle(82)
DECKS = {"D9": D9, "D": D}
if which.startswith("ctrl"):
    k = int(which[4:])
    rng = random.Random(716 + k)
    for name in ("D9", "D"):
        head = DECKS[name][:74]
        rng.shuffle(head)
        DECKS[name] = head + DECKS[name][74:]
MACHINES = [(b, f, u, sg, k) for b in ("D9", "D") for f in ("F2", "F3") for u in (0, 1)
            for sg in (1, -1) for k in ("KX", "KY", "KXY")]
out = []
for mc in MACHINES:
    bname, frame, rot, sign, key = mc
    ys_all = []
    ok = True
    for msg in msgs:
        ys, f = y_stream(start_deck(DECKS[bname], msg, frame), payload(msg, frame), rot)
        if f is not None:
            ok = False
        ys_all.append(ys)
    name = f"{bname}/{frame}/U{rot}/{'+' if sign == 1 else '-'}/{key}"
    if not ok:
        out.append({"machine": name, "top_read": True})
        continue
    for L in Ls:
        if time.time() - t0 > budget:
            out.append({"machine": name, "L": L, "status": "time budget"})
            continue
        masks = pres_to_int_masks(options_direct(ys_all, L, sign, key))
        lb = max(min(popcount(v) for v in row) for row in masks)
        sym = translation_symmetric(sign, key)
        lo, hi, unknown = lb, None, False   # min union in [lo, hi]; hi None = no feasible limit found yet
        top = 82
        if walk_from is not None:
            lim = max(lb, walk_from)
            lo = lim  # REJECT at walk_from - 1 is known from eyes.py (37 for every cell)
            while lim <= top:
                r = search_A(masks, lim, cap=1_000_000, fix=pick_fix(masks, lim) if sym else None)
                if r.verdict == "FEASIBLE":
                    hi = lim
                    break
                if r.verdict == "UNKNOWN":
                    unknown = True
                    break
                lo = lim + 1
                lim += 1
        while walk_from is None and lo < (hi if hi is not None else top + 1):
            lim = lo if hi is None and lo == lb else (lo + (hi if hi is not None else top)) // 2
            r = search_A(masks, lim, cap=1_000_000, fix=pick_fix(masks, lim) if sym else None)
            if r.verdict == "FEASIBLE":
                hi = lim
            elif r.verdict == "REJECT":
                lo = lim + 1
            else:
                unknown = True
                break
            if hi is None and lo > top:
                break
        out.append({"machine": name, "L": L, "single_bound": lb, "lower_bound": lo, "upper_bound": hi,
                    "min_union": hi if (hi is not None and hi == lo) else None, "capped": unknown})
    print(name, round(time.time() - t0, 1), flush=True)
json.dump(out, open(f"margin_{which}{'_walk' if walk_from else ''}.json", "w"))
print("done", which, round(time.time() - t0, 1))
