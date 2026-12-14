"""W765 descriptive: where the same-clock equal glyphs (other cells) lie; uniform-glyph expectation."""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w765lib as L
eyes = L.load_eyes()
cnt = collections.Counter(); n = collections.Counter(); exp = 0.0; eqcells = []
for p, q, c, w in L.cells(eyes):
    if w:
        continue
    n[(p, q)] += 1
    exp += 1 / 82 if eyes[p][c - 1] == eyes[q][c - 1] else 81 / 82 / 82
    if eyes[p][c] == eyes[q][c]:
        cnt[(p, q)] += 1
        eqcells.append((L.SHORT[p], L.SHORT[q], c))
out = {"other_cells": sum(n.values()), "K_glyph": sum(cnt.values()), "uniform_expectation": round(exp, 2),
       "by_pair": {L.SHORT[a] + "/" + L.SHORT[b]: [cnt[(a, b)], n[(a, b)]] for (a, b) in sorted(n)},
       "equal_cells": eqcells}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "glyph_desc.json"), "w"), indent=0)
print(out["other_cells"], out["K_glyph"], out["uniform_expectation"])
print({k: v for k, v in out["by_pair"].items() if v[0]})
print(eqcells)
