"""POST HOC (after Part B): on the eyes, do the decoder's states re-merge where post-split ciphertext re-agrees?"""
import sys, json, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import w699lib as L
wires = L.load()
D, h = L.shuffle_states(82); D9, s9 = L.shuffle_states(9)
DECKS = {"D": (D, h), "D9": (D9, s9)}
MENU = list(itertools.product(("D", "D9"), ("stop", "S"), ("lin", "cyc"), ("R", "mod"), (1, -1), ("x", "c"),
                              ("add", "addG", "mul"), ("c1", "c3")))
PAIRS = list(itertools.combinations(range(9), 2))
out = {}; worst = 0
for st in MENU:
    dname, start, lmode, dmode, sign, zmode, fb, frame = st
    B, stop = DECKS[dname]; s0 = stop if start == "stop" else L.S
    fs = 1 if frame == "c1" else 3
    lists = L.lists_for(B, lmode)
    dec = []
    for w in wires:
        xs, sts, fin = L.decode(w[fs:], w[fs - 1], B, s0, lmode, dmode, sign, zmode, fb, lists)
        dec.append((xs, sts))
    explained = coinc = 0; merged_positions = 0
    for a, b in PAIRS:
        wa, wb = wires[a], wires[b]
        k = 1
        while wa[k] == wb[k]:
            k += 1
        for j in range(k + 1, min(len(wa), len(wb))):
            if j < fs:
                continue
            same_state = dec[a][1][j - fs] == dec[b][1][j - fs]
            merged_positions += same_state
            if wa[j] == wb[j]:
                if same_state and wa[j - 1] == wb[j - 1]:
                    explained += 1
                else:
                    coinc += 1
    out["/".join(map(str, st))] = dict(explained=explained, coincidental=coinc, merged_state_positions=merged_positions)
    worst = max(worst, explained)
summary = dict(settings=len(MENU), max_explained=worst,
               settings_with_any_merge=sum(v["merged_state_positions"] > 0 for v in out.values()),
               coincidental_range=[min(v["coincidental"] for v in out.values()), max(v["coincidental"] for v in out.values())])
json.dump(dict(summary=summary, per_setting=out), open(L.OUT / "merge_check.json", "w"), indent=0)
print(summary)
