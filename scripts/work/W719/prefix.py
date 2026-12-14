"""Descriptive: shortest per-panel prefix (events per panel) at which forced singletons exceed 37 (and 27)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import w719lib as L, controls as C
W = L.W
wires = W.load_wires()
out = []
for c in C.cells():
    deck, stop, start, word, sel = c
    st = W.Setting(deck, stop, start, 0, "group", word, "book", sel)
    ev = L.cell_events(st.B, st.k, sel, stop, st.initial_prev(), [w[start:] for w in wires])
    res = {}
    for A in (37, 27):
        for T in range(1, 140):
            cons = L.by_entry([pe[:T] for pe in ev], 82)
            nf = sum(1 for e in cons if not L.single_feasible(e, cons[e], sel, 82)[2:].any())
            if nf > A:
                res[A] = T
                break
    e1 = L.by_entry([ev[0]], 82)
    res["E1_alone_forced"] = sum(1 for e in e1 if not L.single_feasible(e, e1[e], sel, 82)[2:].any())
    out.append((C.cell_label(c), res))
json.dump(out, open(L.OUT / "prefix.json", "w"))
t37 = sorted(r[37] for _, r in out); t27 = sorted(r[27] for _, r in out); e1 = sorted(r["E1_alone_forced"] for _, r in out)
print("prefix to >37 forced: min/med/max", t37[0], t37[40], t37[-1], "| >27:", t27[0], t27[40], t27[-1])
print("E1 alone forced singletons min/med/max", e1[0], e1[40], e1[-1])
