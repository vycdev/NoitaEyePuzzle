"""Deck-free check: under ciphertext feedback (z = glyph+1) the state path is fixed by s0 and the glyphs alone.
For add / addG / mul, do any two messages' states re-merge at aligned positions after their first split?
The merge condition does not depend on s0 (difference for add/addG, ratio for mul); checked at three s0 values."""
import sys, json, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import w699lib as L
wires = L.load()
res = {}
for fb in ("add", "addG", "mul"):
    for fs in (1, 3):
        merges = 0; checked = 0
        for s0 in (L.S, L.H, 1):
            paths = []
            for w in wires:
                s = s0; st = []
                for c in w[fs:]:
                    st.append(s); s = L.nxt(L.G * s % L.P, c + 1, fb)
                paths.append(st)
            for a, b in itertools.combinations(range(9), 2):
                k = 1
                while wires[a][k] == wires[b][k]:
                    k += 1
                for j in range(k + 1, min(len(wires[a]), len(wires[b]))):
                    checked += 1
                    merges += paths[a][j - fs] == paths[b][j - fs]
        res["%s/c%d" % (fb, fs)] = dict(positions_checked=checked, merged=merges)
json.dump(res, open(L.OUT / "deckfree_zc.json", "w"), indent=1)
print(res)
