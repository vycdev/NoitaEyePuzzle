"""W735: forward replay of every unmasked eye trace, and the fixed rule applied to the planted encodings."""
import json
import os
import sys

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w735lib as W  # noqa: E402
L = W.L

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(137)
n = 0
for bname, start in W.FRAMES:
    B = decks[bname]
    fp = W.first_prev(B, start)
    for name, (F, Fi) in MP.items():
        for w in wires:
            z = W.unmask(W.sd_trace(B, w[start:], fp), Fi)
            y = [int(F[t][z[t]]) for t in range(len(z))]
            assert list(w[:start]) + W.sd_encode(B, y, fp) == list(w)
            n += 1
out = {"forward_replays_exact": n}

# rule on plants (true model): p = (1 + #R_dist <= E_plant) / 2000 for the plant's own cell
R = json.load(open(f"{OUT}/R_full.json"))
rows = json.load(open(f"{OUT}/qual_plants_rows.json"))
ps = []
for lang, bname, start, mname, d, law, Rp, Ep in rows:
    r = np.array(R[f"{lang}/c{start}/{law}/d{d}"])
    ps.append((1 + int((r <= Ep).sum())) / 2000)
ps = np.array(ps)
out["plants_single_cell_p"] = {"n": len(ps), "n_le_.01/6": int((ps <= .01 / 6).sum()),
                               "median": float(np.median(ps)), "min": float(ps.min())}
json.dump(out, open(f"{OUT}/replay.json", "w"), indent=1)
print(out)
