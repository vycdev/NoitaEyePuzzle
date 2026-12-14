"""W735 post-hoc diagnostic (not part of the rule): eye Emax with shared-opening copies collapsed."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w735lib as W
L = W.L
wires = L.load_wires(); decks = L.decks(); MP = W.all_maps(137)
out = {}
for bname, start in W.FRAMES:
    B = decks[bname]; fp = W.first_prev(B, start)
    best = 0; per = {}
    for name, (F, Fi) in MP.items():
        zs = [list(map(int, W.unmask(W.sd_trace(B, w[start:], fp), Fi))) for w in wires]
        ps = W.pair_set(zs, 3)
        keep = []
        for (p, t), (q, u) in ps:
            def dup(pp, tt):  # triple lies inside a copied opening of a partner panel
                return (pp in (1, 2) and tt + 2 <= 24 - start) or (pp in (7, 8) and tt + 2 <= 20 - start)
            if dup(p, t) or dup(q, u):
                continue
            keep.append(((p, t), (q, u)))
        per[name] = len(keep); best = max(best, len(keep))
    out[f"{bname}/c{start}"] = {"Emax_collapsed": best, "per_map": per}
json.dump(out, open("out/diag_collapsed.json", "w"), indent=1)
print({k: v["Emax_collapsed"] for k, v in out.items()})
