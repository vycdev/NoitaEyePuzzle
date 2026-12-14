"""W701 context null: 99 control decks per B that permute B[0..73] (Random(701)), keep slots 74..82.
Same 36 settings per deck, all L; records each setting's minimum width W and nonzero-cell counts."""
import json
import random
import sys
import time

from w701lib import FRAMES, SETTINGS, chain_max_fast, counts_from_max, load_messages, min_width, payload, shuffle, \
    start_deck, y_stream

bname = sys.argv[1]
t0 = time.time()
msgs = load_messages("messages.json")
B0 = shuffle(9)[0] if bname == "D9" else shuffle(82)[0]
rng = random.Random(701)
if bname == "D":
    for _ in range(99):  # use a separate block of draws for D
        rng.random()
out = []
for rep in range(99):
    head = B0[:74]
    rng.shuffle(head)
    B = head + B0[74:]
    ycache = {}
    for frame in FRAMES:
        for rot in (0, 1):
            ys_all, fail = [], False
            for msg in msgs:
                ys, f = y_stream(start_deck(B, msg, frame), payload(msg, frame), rot)
                fail |= f is not None
                ys_all.append(ys)
            ycache[frame, rot] = (ys_all, fail)
    rec = {"rep": rep, "W_min": {}, "nonzero": {"27": 0, "30": 0, "37": 0}}
    for (b, frame, rot, sign, key) in SETTINGS:
        if b != bname:
            continue
        ys_all, fail = ycache[frame, rot]
        name = f"{frame}/U{rot}/{'+' if sign == 1 else '-'}/{key}"
        if fail:
            rec["W_min"][name] = None
            continue
        Lmax = max(map(len, ys_all))
        wmin = 999
        for L in range(1, Lmax + 1):
            mx = chain_max_fast(ys_all, L, sign, key)
            wmin = min(wmin, min_width(mx))
            for A in (27, 30, 37):
                if counts_from_max(mx, A)[0]:
                    rec["nonzero"][str(A)] += 1
        rec["W_min"][name] = wmin
    out.append(rec)
    print(bname, rep, min(v for v in rec["W_min"].values() if v is not None), rec["nonzero"],
          round(time.time() - t0, 1), flush=True)
json.dump(out, open(f"null_{bname}.json", "w"))
