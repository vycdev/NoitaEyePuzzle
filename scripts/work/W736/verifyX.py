"""Independent re-checks of Arm X: (1) a second closure built per clock from raw events (no pair list),
(2) earliest failing clock bound, (3) late arm without the openings, (4) explicit sigma-domain solver."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, time
import w736lib as w

def closure2(ys, d):
    """Per clock t: events (a = rank at t, b = rank at t-d). sigma_t bijective => H-class(b) -> T-class(a) must be
    a well-defined injective map. Merge T classes of events sharing an H class and H classes of events sharing a
    T class, until no clock changes. Plain dict-of-sets classes, no union-find, no pair constraints."""
    Tcl = {r: frozenset([r]) for r in range(82)}
    Hcl = {r: frozenset([r]) for r in range(82)}
    n = max(len(y) for y in ys)
    clocks = [[(ys[p][t], ys[p][t - d]) for p in range(9) if t < len(ys[p])] for t in range(d, n)]
    changed = True
    while changed:
        changed = False
        for ev in clocks:
            byH = {}
            byT = {}
            for a, b in ev:
                byH.setdefault(Hcl[b], set()).add(Tcl[a])
                byT.setdefault(Tcl[a], set()).add(Hcl[b])
            for cls in byH.values():
                if len(cls) > 1:
                    u = frozenset().union(*cls)
                    for r in u:
                        Tcl[r] = u
                    changed = True
            for cls in byT.values():
                if len(cls) > 1:
                    u = frozenset().union(*cls)
                    for r in u:
                        Hcl[r] = u
                    changed = True
            if changed:
                break
    return Tcl, Hcl

def parts(cl):
    return sorted(sorted(s) for s in set(cl.values()))

def uf_parts(u):
    g = {}
    for r in range(82):
        g.setdefault(u.find(r), []).append(r)
    return sorted(sorted(v) for v in g.values())

SIGCAP = int(os.environ.get("W736_SIGCAP", "0"))


def main():
    wires = w.load_wires()
    decks = w.load_decks()
    rows = []
    t0 = time.time()
    for bn, B in decks.items():
        for rule in w.RULES:
            ys = w.trace(B, wires, rule)
            st = w.start_of(rule)
            for d in range(1, 13):
                cons = w.constraints(ys, d)
                uT, uH, steps, fatal = w.closure(cons, maxT=999)
                Tc2, Hc2 = closure2(ys, d)
                same = parts(Tc2) == uf_parts(uT) and parts(Hc2) == uf_parts(uH)
                maxT = max(len(s) for s in Tc2.values())
                maxH = max(len(s) for s in Hc2.values())
                # earliest clock bound L: constraints at clocks t < L only
                lo, hi = d + 1, max(len(y) for y in ys)
                def fails(L):
                    yy = [y[:L] for y in ys]
                    _, _, _, f = w.closure(w.constraints(yy, d))
                    return f is not None
                assert fails(hi)
                while lo < hi:
                    mid = (lo + hi) // 2
                    if fails(mid):
                        hi = mid
                    else:
                        lo = mid + 1
                first_fail_len = lo
                # late arm: keep constraints with t - d >= 25 - start (both clocks at c25 or later)
                late = [c for c in cons if True]
                n = max(len(y) for y in ys)
                lcons = set()
                import itertools
                for t in range(max(d, 25 - st + d), n):
                    act = [p for p in range(9) if t < len(ys[p])]
                    for p, q in itertools.combinations(act, 2):
                        a, b, a2, b2 = ys[p][t], ys[q][t], ys[p][t - d], ys[q][t - d]
                        a, b = min(a, b), max(a, b); a2, b2 = min(a2, b2), max(a2, b2)
                        if not (a == b and a2 == b2):
                            lcons.add((a, b, a2, b2))
                _, _, _, lf = w.closure(sorted(lcons))
                lmax = None
                if lf is None:
                    uTl, _, _, _ = w.closure(sorted(lcons), maxT=999)
                    lmax = max(uTl.sz[uTl.find(r)] for r in range(82))
                sg = w.sigma_solver(ys, d, cap=SIGCAP) if SIGCAP else {"status": "not run", "nodes": 0}
                row = {"deck": bn, "rule": "%s %s" % rule, "d": d, "closures_agree": same, "full_max_tclass": maxT,
                       "full_max_hclass": maxH, "first_fail_clock_len": first_fail_len,
                       "late_excluded": lf is not None, "late_big": lf[1] if lf else lmax,
                       "sigma_solver": sg["status"], "sigma_nodes": sg["nodes"]}
                rows.append(row)
                print(row, flush=True)
    json.dump(rows, open(os.environ.get("W736_OUT", "out") + "/verifyX.json", "w"))
    print("seconds", round(time.time() - t0, 1))

if __name__ == "__main__":
    main()
