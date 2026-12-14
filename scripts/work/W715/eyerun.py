"""W715 eye run: Part A literal keys, Part B arbitrary word keys, Part C E1/W1 rejoin."""
import sys, json, time
sys.setrecursionlimit(50000)
import w715lib as L
import replay715 as R2
from controls import litkey, LIT, compare

OUT = L.OUT; OUT.mkdir(parents=True, exist_ok=True)
wires = L.load()
dk = L.decks()
CELLS = L.cells(dk)
res = {"partA": [], "partB": [], "partC1": [], "partC2": [], "partC2local": []}


def hdr_of(cell):
    return 1 if cell.frame == "c1" else 3


# ---------------- Part A ----------------
def partA():
    lines = []
    for cell in CELLS:
        m = R2.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
        for A in (27, 30):
            for w in LIT:
                kf = litkey(w)
                pan = []
                for i in range(9):
                    pre, seq, prev = cell.frame_split(wires[i])
                    xs, fl = L.decode_literal(cell, seq, prev, kf, A)
                    # raw re-encryption (independent forward replay) of the raw ranks
                    raw = []
                    s = cell.stop; j = 0; pv = prev
                    for c in seq:
                        u = L.G * s % L.P; d = L.R(82, u)
                        x = (cell.idx[pv][c] - d - kf(j)) % 82
                        raw.append(x)
                        if x == A - 1:
                            s = cell.stop; j = 0
                        else:
                            s = cell.nxt(u, c); j += 1
                        pv = c
                    re = pre + R2.forward(m, raw, prev, kf, A)
                    exact = re == wires[i]
                    legal = sum(f == "ok" for f in fl)
                    run = best = 0
                    for f in fl:
                        run = run + 1 if f == "ok" else 0
                        best = max(best, run)
                    first_bad = next((t for t, f in enumerate(fl) if f != "ok"), None)
                    txt = "".join("_" if f == "empty" else ("#" if f != "ok" else L.RENDER["EN27" if A == 27 else "FI30"][x])
                                  for x, f in zip(xs, fl))
                    pan.append({"panel": L.PANELS[i], "legal_frac": round(legal / len(fl), 3), "longest_legal": best,
                                "first_bad": first_bad, "exact": exact})
                    lines.append(f"{cell.name}\t{'EN27' if A == 27 else 'FI30'}\t{w}\t{L.PANELS[i]}\t{txt}")
                res["partA"].append({"cell": cell.name, "A": A, "key": w, "panels": pan,
                                     "all_exact": all(p["exact"] for p in pan),
                                     "complete_panels": sum(p["first_bad"] is None for p in pan)})
    path = OUT / "partA_literal_renderings.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    allp = [p for r in res["partA"] for p in r["panels"]]
    res["partA_summary"] = {"settings": len(res["partA"]), "panels": len(allp),
                            "exact_reencrypt": sum(p["exact"] for p in allp),
                            "complete_panels": sum(p["first_bad"] is None for p in allp),
                            "max_legal_frac": max(p["legal_frac"] for p in allp),
                            "max_longest_legal": max(p["longest_legal"] for p in allp),
                            "panels_ge60pct": sum(p["legal_frac"] >= 0.6 for p in allp),
                            "panels_run_ge12": sum(p["longest_legal"] >= 12 for p in allp)}
    print("A", res["partA_summary"], flush=True)


# ---------------- Part B / C ----------------
def body_index(cell, c):
    return c - hdr_of(cell)


def merge_probe_factory(cell, seqs, prevs, pidx=(0, 1)):
    def probe(spaces):
        a, b = pidx
        sa = L.states_along(cell, seqs[a], prevs[a], spaces[a])
        sb = L.states_along(cell, seqs[b], prevs[b], spaces[b])
        out = []
        for c in (38, 30):
            t = body_index(cell, c)
            out.append(t < len(sa) and t < len(sb) and sa[t] == sb[t])
        return tuple(out)
    return probe


def search(cell, A, panels, cut=None, cap1=2_000_000, cap2=20_000_000):
    seqs = []; prevs = []
    for i in panels:
        pre, seq, prev = cell.frame_split(wires[i])
        if cut is not None:
            seq = seq[: cut - len(pre) + 1]
        seqs.append(seq); prevs.append(prev)
    tr = [L.traces(cell, s, p) for s, p in zip(seqs, prevs)]
    t0 = time.time()
    r1 = L.segment_join(tr, 82, A, cap=cap1, sol_limit=100000)
    t1 = time.time()
    m = R2.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
    probe = merge_probe_factory(cell, seqs, prevs) if (0 in panels and 1 in panels) else None
    r2 = R2.eventwise([m] * len(seqs), seqs, prevs, A, L.WCAP, cap=cap2, merge_probe=probe, sol_limit=100000)
    t2 = time.time()
    agree = (not r1["capped"]) and (not r2["capped"]) and compare(r1, r2, 82)
    merged = None
    if probe and not r1["capped"]:
        merged = {"m38": 0, "m30": 0, "both": 0}
        for sgm, dm in r1["solutions"]:
            a, b = probe(list(sgm))
            merged["m38"] += a; merged["m30"] += b; merged["both"] += a and b
    return {"cell": cell.name, "A": A, "count1": r1["count"], "count2": r2["count"], "capped1": r1["capped"],
            "capped2": r2["capped"], "agree": agree, "branches": r1["branches"], "events": r2["events"],
            "t": [round(t1 - t0, 2), round(t2 - t1, 2)], "merged_I1": merged,
            "tally_I2": {str(k): v for k, v in r2["tally"].items()}}


def partB():
    for cell in CELLS:
        for A in (27, 30, 37):
            r = search(cell, A, list(range(9)))
            res["partB"].append(r)
            print("B", r, flush=True)


def partC():
    for cell in CELLS:
        h = hdr_of(cell)
        _, s0, p0 = cell.frame_split(wires[0]); _, s1, p1 = cell.frame_split(wires[1])
        row = {"cell": cell.name}
        for c in (37, 29):
            t = c - h
            i0 = cell.idx[s0[t - 1]][s0[t]]; i1 = cell.idx[s1[t - 1]][s1[t]]
            row[f"c{c}_index_E1_W1"] = [i0, i1]
            row[f"c{c}_same_index"] = i0 == i1
        res["partC1"].append(row)
        print("C1", row, flush=True)
        for A in (27, 30, 37):
            r = search(cell, A, [0, 1])
            res["partC2"].append(r); print("C2", r, flush=True)
            r = search(cell, A, [0, 1], cut=50)
            res["partC2local"].append(r); print("C2'", r, flush=True)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    t0 = time.time()
    if what in ("A", "all"):
        partA()
    if what in ("B", "all"):
        partB()
    if what in ("C", "all"):
        partC()
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / f"eyerun_{what}.json").write_text(json.dumps(res, indent=1, default=str))
    print("done", res["seconds"])
