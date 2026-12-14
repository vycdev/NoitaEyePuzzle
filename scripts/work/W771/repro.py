"""W771 step 1: reproduce W758F supp2's 75/43 with W758F's own code (W765's 67/46 via scripts/work/W765/desc_glyph.py).
Usage: python -I scripts/work/W771/repro.py"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for cand in (HERE.parent / 'W758F', HERE / 'ref'):
    if (cand / 'supp2.py').exists():
        sys.path.insert(0, str(cand))
        break
sys.path.insert(0, str(HERE))
import supp
import supp2
import w771lib as L

rows = supp.eye_rows()
lens = [len(r) for r in rows]
S = supp2.prefix_spans(rows)
pos = supp2.positions(lens, S)
eye = supp.count_equal(rows, pos)
rng = random.Random(758011)
null = []
for _ in range(4000):
    rr = supp2.uniform_packet(rng, lens, S)
    for (i, j), s in S.items():
        for c in range(1, s + 1):
            if rows[i][c] == rows[j][c]:
                rr[j][c] = rr[i][c]
    null.append(supp.count_equal(rr, pos))
G1, G2 = {0, 1, 2}, {6, 7, 8}
eq = [(i, j, c) for i, j, c in pos if rows[i][c] == rows[j][c]]
inwin = [(supp.NAMES[i] + '/' + supp.NAMES[j], c) for i, j, c in eq
         if (i in G1 and j in G1 and c <= 55) or (i in G2 and j in G2 and c <= 42)]
out = dict(eye=eye, cells=len(pos), null_mean=sum(null) / len(null), p_ge=(sum(c >= eye for c in null) + 1) / 4001,
           cells_inside_near_copy_windows=sorted(inwin), remaining=len(eq) - len(inwin))
print(out)
json.dump(out, open(L.OUT / 'repro_w758f.json', 'w'), indent=1)
