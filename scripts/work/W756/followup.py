"""W756 follow-up: named row orders (identity, reversed, 8 keyword orders and their inverses), any first row,
supplied or free digits, exact decision on the cells that pass the split pre-check."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w756lib as L  # noqa: E402


def orders(cell):
    A = cell.A
    out = [("identity", list(range(A))), ("reversed", [A - 1 - j for j in range(A)])]
    seen = {tuple(o) for _, o in out}
    for w in L.KEYS:
        pi = cell.pi_keyed(w)
        inv = [0] * A
        for j, u in enumerate(pi):
            inv[u] = j
        for name, o in ((w, pi), (w + "^-1", inv)):
            if tuple(o) not in seen:
                seen.add(tuple(o))
                out.append((name, o))
    return out


def main():
    split = json.load((L.OUT / "split.json").open())
    surv = [s["cid"] for s in split if s["split_ok"]]
    wires = L.eye_wires()
    meta = []
    with (L.GEN / "fuS.in").open("w") as fS, (L.GEN / "fuF.in").open("w") as fF:
        for cid in surv:
            cell = L.Cell(cid)
            yss = [L.trace(cell, w) for w in wires]
            for i, (name, pi) in enumerate(orders(cell)):
                pre = list(enumerate(pi))
                L.write_case(fS, f"fu{cid}S{i}", cell, yss, "S", preset=pre)
                L.write_case(fF, f"fu{cid}F{i}", cell, yss, "F", preset=pre)
                meta.append(dict(cid=cid, i=i, order=name))
    json.dump(meta, (L.OUT / "followup_meta.json").open("w"), indent=0)
    print("cells", len(surv), "cases per arm", len(meta))


if __name__ == "__main__":
    main()
