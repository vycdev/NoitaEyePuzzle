"""W719 eye run: all 80 cells, necessary-condition bounds over every 82-entry book. python -I eyerun.py"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w719lib as L  # noqa: E402
import controls as C  # noqa: E402
W = L.W
OUT = L.OUT
OUT.mkdir(exist_ok=True)


def w709_trace_check(st, payload):
    """Cross-check events against W709's own decoder (book feedback): its v-trace must equal our previous b."""
    _, _, _, _, vs = W.decode(st, payload)
    return vs


def main():
    wires = W.load_wires()
    rows = []
    t0 = time.time()
    for ci, c in enumerate(C.cells()):
        deck, stop, start, word, sel = c
        st = W.Setting(deck, stop, start, 0, "group", word, "book", sel)
        panels = [w[start:] for w in wires]
        ev = L.cell_events(st.B, st.k, sel, stop, st.initial_prev(), panels)
        for pe, pl in zip(ev, panels):                       # replay check against W709's decoder
            vs = w709_trace_check(st, pl)
            assert vs[0] == 0 and all(vs[t + 1] == pe[t][1] for t in range(len(pe) - 1))
        ml = [(ev[0][cc - start][1], ev[1][cc - start][1]) for cc in range(37, 50)]
        ml2 = [(ev[0][cc - start][1], ev[1][cc - start][1]) for cc in range(29, 33)]
        res = L.analyse(ev, sel, verify=True, mustlink=ml + ml2)
        compat = {f"{a}-{b}": ms for (a, b), ms in res["compat"].items()}
        row = dict(cell=C.cell_label(c), events=res["events"], distinct_constraints=res["distinct_constraints"],
                   visited=res["visited"], forced=res["forced"], rest=res["rest"], edges=res["edges"],
                   clique=res["clique"], lb=res["lb_clique"],
                   colour={A: v for A, v in res["colour"].items()}, pair_instances=res["pair_instances"],
                   compatible_pairs=compat,
                   single_sizes={str(e): [int(m) for m in range(2, 83) if res["single"][e][m]] for e in res["rest"]},
                   mustlink_c37_49=[list(x) for x in res["mustlink"][:13]],
                   mustlink_c29_32=[list(x) for x in res["mustlink"][13:]])
        rows.append(row)
        print(ci, row["cell"], "visited", row["visited"], "forced", len(row["forced"]), "lb", row["lb"],
              {A: v[0] for A, v in row["colour"].items()}, round(time.time() - t0, 1), flush=True)
    (OUT / "eye_cells.json").write_text(json.dumps(rows, indent=0))


if __name__ == "__main__":
    main()
