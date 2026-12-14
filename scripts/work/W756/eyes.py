"""W756 eye run: literal menu (384), universal split pre-check (two implementations), export of surviving cells."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w756lib as L  # noqa: E402

HERE = Path(__file__).resolve().parent
GEN = L.GEN
OUT = L.OUT
PANELS = L.base.PANELS


def literal(cell, wires, yss):
    rows = []
    for word in L.KEYS:
        pi = cell.pi_keyed(word)
        lens, texts, fails = [], [], []
        for wire, ys in zip(wires, yss):
            js, fail = L.decode_literal(cell, ys, cell.A, pi, cell.tape)
            js2, fail2 = L.decode_forward(cell, wire, cell.A, pi, cell.tape)
            assert (js, fail) == (js2, fail2)
            n = len(js)
            assert L.encode_wire(cell, wire[:cell.frame], cell.A, pi, cell.tape, js) == wire[:cell.frame + n]
            lens.append(n)
            texts.append("".join(cell.alpha[j] for j in js))
            fails.append(fail)
        rows.append(dict(word=word, lens=lens, texts=texts, complete=[f is None for f in fails]))
    return rows


def split_check_table(cell, yss):
    """Implementation 1 (decode table). For every clock, panels with identical y-prefix share letters, so all their
    distinct y values must decode legally from one common row (t = 0: rows 0..A, else 0..A-1)."""
    A = cell.A
    T = max(len(y) for y in yss)
    events = []
    for t in range(T):
        groups = {}
        for p, ys in enumerate(yss):
            if len(ys) > t:
                groups.setdefault(tuple(ys[:t]), []).append(p)
        for hist, ps in groups.items():
            vals = sorted({yss[p][t] for p in ps})
            if len(vals) < 2 and t > 0:
                continue
            rng = range(A + 1) if t == 0 else range(A)
            ok = [r for r in rng if all(cell.D[r][v] >= 0 for v in vals)]
            events.append(dict(t=t, panels=[PANELS[p] for p in ps], nvals=len(vals), rows=ok))
            if not ok:
                return False, events
    return True, events


def split_check_physical(cell, wires):
    """Implementation 2 (raw glyphs, physical deletion lists, explicit letters). Same rule."""
    A, f = cell.A, cell.frame
    first = None
    T = max(len(w) for w in wires) - f
    for t in range(T):
        c = f + t
        groups = {}
        for p, w in enumerate(wires):
            if len(w) > c:
                groups.setdefault(tuple(w[f:c]), []).append(p)
        for hist, ps in groups.items():
            glyphs = sorted({wires[p][c] for p in ps})
            if len(glyphs) < 2 and t > 0:
                continue
            prev = (cell.B[0] if f == 1 else wires[ps[0]][2]) if t == 0 else wires[ps[0]][c - 1]
            deck = [g for g in cell.B if g != prev]
            rng = range(A + 1) if t == 0 else range(A)
            ok = [r for r in rng
                  if all(any(deck[cell.Q[r][cell.C[j]]] == g for j in range(A)) for g in glyphs)]
            if not ok:
                return False, (t, [PANELS[p] for p in ps])
    return True, None


def main():
    wires = L.eye_wires()
    summary = []
    lit_all = []
    with (GEN / "eyeS.in").open("w") as fS, (GEN / "eyeF.in").open("w") as fF:
        for cid in range(len(L.CELLS)):
            cell = L.Cell(cid)
            yss = [L.trace(cell, w) for w in wires]
            lit = literal(cell, wires, yss)
            lit_all.append(dict(cid=cid, label=cell.label(), rows=lit))
            ok1, ev = split_check_table(cell, yss)
            ok2, where = split_check_physical(cell, wires)
            assert ok1 == ok2
            last = ev[-1]
            summary.append(dict(cid=cid, label=cell.label(), split_ok=ok1,
                                fail_t=None if ok1 else last["t"], fail_panels=None if ok1 else last["panels"],
                                split_events=[(e["t"], e["nvals"], len(e["rows"])) for e in ev if e["nvals"] >= 2]))
            if not ok1:
                assert where[0] == last["t"]
            if ok1:
                L.write_case(fS, f"eye{cid}S", cell, yss, "S")
                L.write_case(fF, f"eye{cid}F", cell, yss, "F")
    json.dump(summary, (OUT / "split.json").open("w"), indent=0)
    json.dump(lit_all, (OUT / "literal.json").open("w", encoding="utf-8"), ensure_ascii=False)
    surv = [s for s in summary if s["split_ok"]]
    print("cells", len(summary), "pass split check", len(surv))
    from collections import Counter
    print("first failing payload clock:", Counter(s["fail_t"] for s in summary if not s["split_ok"]))
    for s in surv:
        print("survivor", s["cid"], s["label"], s["split_events"])


if __name__ == "__main__":
    main()
