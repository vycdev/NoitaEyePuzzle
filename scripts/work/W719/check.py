"""Independent checker for W719 exclusions (imports nothing from w719lib or w709lib).

Rebuilds the decks with Schrage arithmetic, the events by positional arithmetic, then re-proves every forced
singleton (for each m = 2..82 a violating pair of points among the nested arcs, all-pairs test) and every clique
edge (for each m and each h the h-decomposed point system has a violating pair, all-pairs test).
python -I check.py <eye_cells.json> <messages.json> <trigrams.csv>
"""
import csv
import json
import sys
import unicodedata

M = 2147483647
N = 82
STOPS = {"s9": 1465118639, "s82": 278659395, "single": 1914101305}
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()


def nxt(s):
    hi, lo = divmod(s, 127773)
    s = 16807 * lo - 2836 * hi
    return s + M if s < 0 else s


def rnd(s, n):
    whole, frac = divmod(s * (n - 1), M)
    return whole + (frac >= (M + 1) // 2)


def deck(nsw):
    d = list(range(83))
    s = 234899046
    for i in range(82, 82 - nsw, -1):
        s = nxt(s)
        j = rnd(s, i + 1)
        d[i], d[j] = d[j], d[i]
    return d, s


def wires(mpath, tpath):
    msg = json.load(open(mpath, encoding="utf-8"))["messages"]
    w = [msg[n]["values"] for n in NAMES]
    rows = {n: [] for n in NAMES}
    for r in csv.DictReader(open(tpath, newline="")):
        rows[r["message"]].append(int(r["digits_base5"], 5))
    assert [rows[n] for n in NAMES] == w
    return w


def events(B, word, sel, stop, start, w):
    k = [ord(c) % N for c in unicodedata.normalize("NFC", word).upper()]
    out = []
    for msg in w:
        prev = B[0] if start == 1 else 5
        v, s, ev = 0, stop, []
        for t, g in enumerate(msg[start:]):
            pg, pp = B.index(g), B.index(prev)
            i = pg - 1 if pp < pg else pg
            a = (k[t % len(k)] + v) % N
            b = (a + i) % N
            if sel == "draw":
                s = nxt(s)
                f = ("d", s)
            else:
                f = ("k", k[t % len(k)])
            ev.append((a, b, f))
            v, prev = b, g
        out.append(ev)
    return out


def fv(f, m):
    return rnd(f[1], m) if f[0] == "d" else f[1] % m


def bad_pair(points):
    """True if some pair of points (pos, value) violates 0 <= dv <= dpos (all-pairs test)."""
    for x in range(len(points)):
        p1, v1 = points[x]
        for y in range(len(points)):
            p2, v2 = points[y]
            if p1 <= p2 and not (0 <= v2 - v1 <= p2 - p1):
                return True
    return False


def single_infeasible(e, cons, m):
    pts = [(0, 0), (N - 1, m - 1)] + [((e - a) % N, fv(f, m)) for a, f in cons]
    return bad_pair(pts)


def pair_infeasible(e1, e2, c1, c2, m):
    d = (e2 - e1) % N
    for h in range(1, m):
        pts = [(0, 0), (1, 1), (d, h), (d + 1, h + 1), (N, m)]
        for a, f in c1:
            ap = (a - e1) % N
            c = fv(f, m)
            pts.append((ap, m - c) if ap else (0, c))          # ap=0: empty arc, count must be 0 -> (0,c) vs (0,0)
        for a, f in c2:
            ap = (a - e1) % N
            c = fv(f, m)
            if ap == d:
                pts.append((d, h + c))                          # empty arc: count c must be 0 -> conflicts with (d,h)
            elif ap < d:
                pts.append((ap, h - c))
            else:
                pts.append((ap, m + h - c))
        if not bad_pair(pts):
            return False
    return True


def main(cpath, mpath, tpath):
    w = wires(mpath, tpath)
    decks = {"D9": deck(9), "D": deck(82)}
    assert decks["D9"][1] == STOPS["s9"] and decks["D"][1] == STOPS["s82"] and nxt(STOPS["s82"]) == STOPS["single"]
    assert decks["D"][0][74:] == [x[0] for x in w]
    cells = json.load(open(cpath))
    summary = []
    for row in cells:
        dk, sl, st, word, sel = row["cell"].split("/")
        B = decks[dk][0]
        stop = STOPS.get(sl)
        ev = events(B, word, sel, stop, int(st[1:]), w)
        cons = {}
        for pe in ev:
            for a, b, f in pe:
                cons.setdefault(b, set()).add((a, f))
        forced, clique = row["forced"], row["clique"]
        assert not set(forced) & set(clique)
        for e in forced:
            for m in range(2, N + 1):
                assert single_infeasible(e, cons[e], m), (row["cell"], "forced", e, m)
        for x in range(len(clique)):
            for y in range(x + 1, len(clique)):
                e1, e2 = clique[x], clique[y]
                for m in range(2, N + 1):
                    assert single_infeasible(e1, cons[e1], m) or single_infeasible(e2, cons[e2], m) or \
                        pair_infeasible(e1, e2, cons[e1], cons[e2], m), (row["cell"], "edge", e1, e2, m)
        lb = len(forced) + len(clique)
        assert lb == row["lb"]
        summary.append((row["cell"], len(forced), len(clique), lb))
    print(json.dumps({"cells_checked": len(summary), "min_lb": min(s[3] for s in summary),
                      "max_lb": max(s[3] for s in summary)}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
