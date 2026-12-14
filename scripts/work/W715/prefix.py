"""W715 post hoc (descriptive): longest decodable prefix under arbitrary word keys, eyes vs 20 head-permuted
decks per deck (slots 0..73 shuffled with Random(715), deal slots and stop state kept). No verdict change."""
import sys, json, random, time
sys.setrecursionlimit(50000)
import w715lib as L
import replay715 as R2

OUT = L.OUT
wires = L.load()
dk = L.decks()
rng = random.Random(715)
NPERM = 20


def heads(B):
    out = []
    for _ in range(NPERM):
        h = B[:74]; rng.shuffle(h)
        out.append(h + B[74:])
    return out


def feasible(cell, A, panels, cut):
    tr = []
    for i in panels:
        pre, seq, prev = cell.frame_split(wires[i])
        if prev == seq[0]:
            return False  # first glyph equals the deleted card: undecodable
        tr.append(L.traces(cell, seq[:cut], prev))
    r = L.segment_join(tr, 82, A, cap=2_000_000, sol_limit=3)
    if r["capped"]:
        raise RuntimeError("cap")
    return r["count"] > 0, r


def longest(cell, A, panels):
    hi = max(len(cell.frame_split(wires[i])[1]) for i in panels)
    lo = 0  # feasible at 0 trivially
    ok, _ = feasible(cell, A, panels, hi)
    if ok:
        return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if feasible(cell, A, panels, mid)[0]:
            lo = mid
        else:
            hi = mid
    return lo


def explicit_check(cell, A, cut):
    """take one E1 solution at this cut, pick explicit key values from its domains, decode with the independent
    brute decoder and confirm the same segmentation (no text rendered)."""
    ok, r = feasible(cell, A, [0], cut)
    if not ok:
        return None
    sgm, dm = r["solutions"][0]
    key = [next(v for v in range(82) if d >> v & 1) for d in dm]
    pre, seq, prev = cell.frame_split(wires[0])
    m = R2.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
    return R2.brute_panel(m, seq[:cut], prev, key, A, L.WCAP) == sgm[0]


if __name__ == "__main__":
    t0 = time.time()
    rows = []
    perms = {dn: heads(dk[dn]) for dn in ("D", "D9")}
    checks = []
    for base in L.cells(dk):
        dn = base.name.split("/")[0]
        for A in (27, 30, 37):
            eye_joint = longest(base, A, list(range(9)))
            eye_pan = [longest(base, A, [i]) for i in range(9)]
            checks.append(explicit_check(base, A, max(1, eye_pan[0])))
            nj = []; np_ = []
            for B in perms[dn]:
                c = L.Cell(B, base.stop, base.frame, base.upd, base.zmode)
                nj.append(longest(c, A, list(range(9))))
                np_.append(sum(longest(c, A, [i]) for i in range(9)) / 9)
            ge_j = sum(x >= eye_joint for x in nj)
            ge_p = sum(x >= sum(eye_pan) / 9 for x in np_)
            row = {"cell": base.name, "A": A, "eye_joint_prefix": eye_joint, "eye_panel_prefix": eye_pan,
                   "null_joint": nj, "null_mean_panel": [round(x, 2) for x in np_],
                   "upper_tail_joint": (ge_j + 1) / (NPERM + 1), "upper_tail_panel": (ge_p + 1) / (NPERM + 1)}
            rows.append(row)
            print(row, flush=True)
    res = {"rows": rows, "explicit_checks": checks, "seconds": round(time.time() - t0, 1)}
    (OUT / "prefix_posthoc.json").write_text(json.dumps(res, indent=1))
    print("explicit", checks.count(True), "of", len(checks), "none", checks.count(None), "done", res["seconds"])
