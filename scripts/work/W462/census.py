"""Reproduce the W462 fixed census from the repository root with python3 -B."""
import csv
import json
from collections import Counter
from itertools import permutations
from pathlib import Path
from time import perf_counter

OUT = Path("results/work/W462")
PANELS = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
ORDERS = ["".join(p) for p in permutations("123")]
NORMAL = "01234"


def physical(rows):
    # Every pair is a zigzag of consecutive half-spacings. Rotate each
    # elementary triple to start at the outer end of its two-eye edge.
    for pair in range(len(rows) // 2):
        pts = sorted((2*c + r%2, [r, c]) for r in (2*pair, 2*pair+1)
                     for c in range(len(rows[r])))
        assert [x for x, _ in pts] == list(range(len(pts)))
        for i in range(0, len(pts), 3):
            left, middle, right = [p for _, p in pts[i:i+3]]
            down = left[0] > middle[0]
            coords = [right, left, middle] if down else [left, right, middle]
            yield pair, ("down" if down else "up"), coords


def inputs():
    panels = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    with open("data/derived/trigrams.csv") as f:
        csv_rows = list(csv.DictReader(f))
    flat = []
    assert list(panels) == PANELS
    for name in PANELS:
        m = panels[name]
        rows = m["rows"]
        assert len(rows) % 2 == 0
        geo = list(physical(rows))
        assert len(geo) == len(m["trigrams"]) == len(m["values"])
        for i, (pair, kind, coords) in enumerate(geo):
            t, c = m["trigrams"][i], csv_rows[len(flat)]
            assert (name, i, pair, kind) == (c["message"], int(c["index"]),
                                            int(c["row_pair"]), c["type"])
            assert (i, pair, kind, coords) == (t["index"], t["row_pair"],
                                               t["type"], t["coordinates"])
            d = tuple(rows[r][s] for r, s in coords)
            assert list(d) == t["digits"] and digits(d) == c["digits_base5"]
            assert int(c["digits_base5"], 5) == int(c["value"]) == t["value"] == m["values"][i]
            flat.append((name, i, int(kind == "down"), c["digits_base5"], d))
    assert len(flat) == len(csv_rows) == 1036
    return flat


def digits(d):
    return "".join(map(str, d))


def pack(chart, side, s):
    return int("".join(chart[0][int(s[int(i)-1])] for i in chart[1+side]), 5)


def replay(chart, side, row):
    # Assign weights to physical vertices rather than reorder the digits.
    order = chart[side+1]
    return sum(int(chart[0][v]) * 5**(2-order.index(str(i)))
               for i, v in enumerate(row, 1))


def toy():
    for rows, expected in [([[3,1,0],[2,4,0]], [82,20]),
                           ([[0,0,2],[0,1,3]], [0,82])]:
        for side, (_, _, coords) in enumerate(physical(rows)):
            d = tuple(rows[r][c] for r, c in coords)
            for up in ("123","132"):
                for down in ("123","132"):
                    chart = NORMAL, up, down
                    v = expected[side]
                    if chart[1+side] == "132":
                        v = {82:86,20:4,0:0}[v]
                    assert replay(chart, side, d) == pack(chart, side, digits(d)) == v


def table(name, rows):
    with (OUT/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def prefixes(flat):
    east = [t for t in flat if t[0] == "east1"]
    bins = [{} for _ in east]
    for p in permutations(NORMAL):
        for u in ORDERS:
            for d in ORDERS:
                chart = digits(p), u, d
                mx = -1
                for (_, i, side, s, row), b in zip(east, bins):
                    v = pack(chart, side, s)
                    assert v == replay(chart, side, row)
                    mx = max(mx, v)
                    b.setdefault(mx, []).append(chart)
    stats = []
    for n, b in enumerate(bins, 1):
        a, second = sorted(b)[:2]
        assert sum(map(len, b.values())) == 4320
        stats.append(dict(length=n, minimum=a, ties=len(b[a]), second=second,
                          at_most_82=sum(len(cs) for k, cs in b.items() if k <= 82),
                          winners=" ".join("/".join(c) for c in b[a]) if len(b[a]) <= 12 else "*"))
    table("prefix.csv", stats)
    print(stats[25:27])
    return bins[25][min(bins[25])]


def summarize(chart, records, body, panel="all"):
    counts = [Counter(), Counter()]
    alt = [set(), set()]
    prev = None
    doubles = []
    for name, i, side, s, row in records:
        if i < body or panel not in ("all", name):
            continue
        v = pack(chart, side, s)
        check = replay(chart, side, row)
        assert v == check
        counts[side][v] += 1
        alt[side].add(check)
        if prev == (name, i-1, v):
            doubles.append(f"{name}.{i-1}")
        prev = (name, i, v)
    u, d = counts
    assert [set(u), set(d)] == alt
    nu, nd = sum(u.values()), sum(d.values())
    support = u.keys() | d.keys()
    lo, hi = min(support), max(support)
    gaps = sorted(set(range(lo, hi+1)) - support)
    tv = sum(abs(u[k]*nd - d[k]*nu) for k in support)
    return dict(chart="/".join(chart), frame="body" if body else "raw", panel=panel,
                n=nu+nd, up_n=nu, down_n=nd, up=len(u), down=len(d),
                overlap=len(u.keys() & d.keys()), size=len(support), low=lo, high=hi,
                holes=len(gaps), missing=" ".join(map(str,gaps)),
                doubles=len(doubles), left_indices=" ".join(doubles),
                tv_num=tv, tv_den=2*nu*nd,
                up_mask=hex(sum(1<<k for k in u)), down_mask=hex(sum(1<<k for k in d)))


if __name__ == "__main__":
    start = perf_counter()
    toy()
    data = inputs()
    rivals = prefixes(data)
    for c in rivals:
        print(c, pack(c, data[26][2], data[26][3]))
    table("rivals.csv", [summarize(c,data,b,p) for c in rivals
                         for b in (0,1) for p in ["all"]+PANELS])
    rows = [summarize((NORMAL,u,d),data,b) for b in (0,1) for u in ORDERS for d in ORDERS]
    table("orders.csv",rows)
    for frame in ("raw","body"):
        group = [r for r in rows if r["frame"] == frame]
        for field in ("size","overlap","holes","doubles","tv_num"):
            print(frame,field,sorted(Counter(r[field] for r in group).items()))
        print([r["chart"] for r in group if not r["holes"]])
    print("seconds",perf_counter()-start)
