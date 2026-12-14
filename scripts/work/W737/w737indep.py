"""W737 independent checker (no code shared with w737lib/w711lib).

Own loaders, Schrage arithmetic, remainder-comparison rounding, physical list building with the predecessor actually
inserted and deleted. Recomputes, per setting, card and size, which (x, m, o) survive the local card test
(relaxed any-order and B order), then forced-member support propagation and the per-size card-count rule, and the
savings bound sum_x max_m (1 - 1/m).  Usage: python w737indep.py <deck> <frame> <h_from> <h_to> <out.json>
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PP = 2147483647
AA = 16807
QQ = PP // AA  # 127773
RR = PP % AA   # 2836
HALFP = PP // 2
_REPO = {"messages.json": "data/derived/messages.json", "trigrams.csv": "data/derived/trigrams.csv"}


def _path(name):
    p = HERE / name
    return p if p.exists() else HERE.parents[2] / _REPO[name]


ORDER = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]


def step(s):
    hi, lo = divmod(s, QQ)
    t = AA * lo - RR * hi
    return t if t > 0 else t + PP


def draw(n, s):
    """floor(((n-1)s + floor(p/2))/p) via quotient and remainder comparison."""
    if n == 1:
        return 0
    q, r = divmod((n - 1) * s, PP)
    return q + (1 if r >= PP - HALFP else 0)


def deal(nsw, extra):
    s = 234899046
    d = list(range(83))
    i = 82
    for _ in range(nsw):
        s = step(s)
        j = draw(i + 1, s)
        d[i], d[j] = d[j], d[i]
        i -= 1
    if extra:
        s = step(s)
    return d, s


def load():
    m = json.load(open(_path("messages.json"), encoding="utf-8"))["messages"]
    rows = [list(m[k]["values"]) for k in ORDER]
    got = {}
    with open(_path("trigrams.csv"), newline="") as f:
        for r in csv.DictReader(f):
            dg = r["digits_base5"]
            v = sum(int(c) * 5 ** (2 - i) for i, c in enumerate(dg))
            assert v == int(r["value"])
            got.setdefault(r["message"], []).append((int(r["index"]), v))
    for k, row in zip(ORDER, rows):
        assert [v for _, v in sorted(got[k])] == row
    return rows


def visits(rows, deck, frame):
    slot = {c: i for i, c in enumerate(deck)}
    vis = [set() for _ in range(83)]
    T = 0
    for row in rows:
        if frame == "c1":
            body, prev = row[1:], None
        else:
            assert row[1] == 66 and row[2] == 5
            body, prev = row[3:], 5
        T = max(T, len(body))
        for t, c in enumerate(body):
            vis[slot[c]].add((t, -1 if prev is None else slot[prev]))
            prev = c
    return [sorted(v) for v in vis], T


def physical_ok(m, o, mode, n_state):
    """mode: ('out',) predecessor not in pool; ('in', side) predecessor in pool on side -1 (before) / +1 (after).
    Build a list of m labels with 'X' at o, insert 'Y' accordingly, delete Y, draw, test X chosen."""
    lst = ["Z"] * m
    lst[o] = "X"
    if mode[0] == "in":
        q = o - 1 if mode[1] < 0 else o + 1
        if q < 0 or q >= m:
            return False
        lst[q] = "Y"
        lst = [c for c in lst if c != "Y"]
    return lst[draw(len(lst), n_state)] == "X"


def local(vis_x, x, m, o, Bmode):
    """Return forced dict y->side or None."""
    modes = []
    for t, y in vis_x:
        s = ST[t]
        out = physical_ok(m, o, ("out",), s)
        if y < 0:
            if not out:
                return None
            modes.append((y, out, set()))
            continue
        sides = set()
        for side in ((-1 if y < x else 1,) if Bmode else (-1, 1)):
            if physical_ok(m, o, ("in", side), s):
                sides.add(side)
        if not out and not sides:
            return None
        modes.append((y, out, sides))
    forced = {y for (y, out, sides) in modes if not out}
    if len(forced) > m - 1:
        return None
    req = {}
    for (y, out, sides) in modes:
        if y in forced:
            if not sides:
                return None
            req.setdefault(y, set(sides))
            req[y] &= sides
            if not req[y]:
                return None
    # a predecessor allowing both sides at every visit is not committed; count only committed sides
    below = sum(1 for v in req.values() if v == {-1})
    above = sum(1 for v in req.values() if v == {1})
    if below > o or above > m - 1 - o or len(req) > m - 1:
        return None
    if Bmode and (x < o or 82 - x < m - 1 - o):
        return None
    return req


def analyse(vis, Bmode):
    live = {}
    for m in range(2, 58):
        d = {}
        for x in range(83):
            for o in range(m):
                r = local(vis[x], x, m, o, Bmode)
                if r is not None:
                    d.setdefault(x, {})[o] = r
        live[m] = d
    local_counts = {m: sum(len(v) for v in d.values()) for m, d in live.items()}
    local_cards = {}
    for m, d in live.items():
        for x in d:
            local_cards.setdefault(x, []).append(m)
    sb_local = sum(1 - 1 / max(v) for v in local_cards.values())
    # support propagation + card count per size
    for m, d in live.items():
        ch = True
        while ch:
            ch = False
            for x in list(d):
                for o in list(d[x]):
                    ok = True
                    for y, sides in d[x][o].items():
                        oy = d.get(y, {})
                        if not any((o2 < o and -1 in sides) or (o2 > o and 1 in sides) for o2 in oy):
                            ok = False
                            break
                    if not ok:
                        del d[x][o]
                        ch = True
                if not d[x]:
                    del d[x]
            if d and len(d) < m:
                d.clear()
                ch = True
    cards = {}
    for m, d in live.items():
        for x in d:
            cards.setdefault(x, []).append(m)
    sb = sum(1 - 1 / max(v) for v in cards.values())
    return {"local_entries": sum(local_counts.values()), "local_cards": len(local_cards),
            "local_savings": round(sb_local, 4), "prop_cards": len(cards), "prop_savings": round(sb, 4),
            "prop_entries": sum(len(v) for d in live.values() for v in d.values()),
            "live_sizes": {str(x): v for x, v in sorted(cards.items())}}


ST = []


def main():
    global ST
    deckname, frame, h0, h1, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    import os
    if os.environ.get("W737_ROWS"):
        rows = json.load(open(os.environ["W737_ROWS"]))
    else:
        rows = load()
    if deckname == "D9":
        deck, s0 = deal(9, False)
    elif deckname == "D82":
        deck, s0 = deal(82, False)
    else:
        deck, s0 = deal(82, True)
    assert deck[74:] == [r[0] for r in rows]
    vis, T = visits(rows, deck, frame)
    res = []
    for h in range(h0, h1 + 1):
        s = step(s0)
        ST = []
        for _ in range(T):
            ST.append(s)
            for _ in range(h):
                s = step(s)
        rec = {"deck": deckname, "frame": frame, "h": h, "stop": s0}
        for mode in ("rel", "B"):
            a = analyse(vis, mode == "B")
            rec[mode] = a
        res.append(rec)
        print(json.dumps({k: (v if k not in ("rel", "B") else {kk: vv for kk, vv in v.items() if kk != "live_sizes"})
                          for k, v in rec.items()}), flush=True)
    json.dump(res, open(outp, "w"), indent=0)
    if os.environ.get("W737_DUMPLOCAL"):
        pass


if __name__ == "__main__":
    main()
