"""W474. Run from repository root with python3 -B scripts/work/W474/screen.py."""
import csv
import json
import random
import time
from collections import Counter
from itertools import groupby
from pathlib import Path

OUT = Path("results/work/W474")
DATA = Path("data/derived")
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
SEED = 20261203474
STATS = ["count", "sum", "alt"]


def load():
    with (DATA / "trigrams.csv").open() as f:
        rows = list(csv.DictReader(f))
    panels = []
    for name in NAMES:
        panel = [r for r in rows if r["message"] == name]
        assert [int(r["index"]) for r in panel] == list(range(len(panel)))
        panels.append(panel)
    assert sum(map(len, panels)) == len(rows) == 1036
    chart = sorted({int(r["value"]) for p in panels for r in p[1:]})
    assert len(chart) == 83
    payloads, widths, targets = [], [], []
    for p in panels:
        ranks = [chart.index(int(r["value"])) for r in p[1:]]
        targets.append((int(p[0]["value"]) % 83, ranks[0]))
        payloads.append(ranks[1:])
        widths.append([len(list(g)) for _, g in groupby(p, lambda r: r["row_pair"])])
    return panels, chart, payloads, widths, targets


def masks(widths):
    sizes = [widths[0]-2, *widths[1:]]
    starts, ends, n = [], [], 0
    for size in sizes:
        assert size > 0
        starts.append(n)
        n += size
        ends.append(n-1)
    result = {}
    for mode in ("all", "full"):
        keep = len(sizes) - int(mode == "full" and widths[-1] < widths[0])
        result["first."+mode] = starts[:keep]
        result["last."+mode] = ends[:keep]
        for k in (3, 4, 5):
            limit = n if mode == "all" else n - n % k
            for r in range(k):
                result[f"{k}.{r}.{mode}"] = list(range(r, limit, k))
    assert len(result) == 28
    return result


def predictions(x, selectors, order=None):
    flat = []
    for ix in selectors.values():
        if order is not None:
            ix = sorted(order[i] for i in ix)
        y = [x[i] for i in ix]
        a, b = sum(y[::2]), sum(y[1::2])
        flat.extend([len(y) % 83, (a+b) % 83, (a-b) % 83])
    return flat


def eliminate(pred, targets):
    # For each comparison, stop at the first discrepancy.
    live = [(i, t) for i in range(len(pred[0])) for t in (0, 1)]
    history = []
    for row, pair in zip(pred, targets):
        live = [(i, t) for i, t in live if row[i] == pair[t]]
        history.append(live)
    return history


def physical(panels, chart):
    # Sort half-column coordinates. Consecutive triples tile the staggered strip.
    docs = json.loads((DATA / "messages.json").read_text())["messages"]
    xs, sizes, heads = [], [], []
    for name, panel in zip(NAMES, panels):
        doc = docs[name]
        rows = doc["rows"]
        assert len(rows) % 2 == 0
        values, lengths = [], []
        for j in range(0, len(rows), 2):
            strip = sorted((2*c+r%2, r, c, v) for r in (j, j+1)
                           for c, v in enumerate(rows[r]))
            assert [a[0] for a in strip] == list(range(len(strip)))
            assert len(strip) % 3 == 0
            lengths.append(len(strip)//3)
            for i in range(0, len(strip), 3):
                offsets = (2, 0, 1) if i % 2 else (0, 2, 1)
                pts = [strip[i+d] for d in offsets]
                digits = "".join(str(p[3]) for p in pts)
                idx = len(values)
                ref = panel[idx]
                assert digits == ref["digits_base5"] and int(ref["row_pair"]) == j//2
                assert ref["type"] == ("down" if i % 2 else "up")
                assert [list(p[1:3]) for p in pts] == doc["trigrams"][idx]["coordinates"]
                values.append(int(digits, 5))
        assert values == doc["values"] == [int(a["value"]) for a in panel]
        sizes.append(lengths)
        heads.append((values[0] % 83, chart.index(values[1])))
        xs.append([chart.index(v) for v in values[2:]])
    return xs, sizes, heads


def alternative(x, lengths, keys, order=None):
    # Select inside explicit chunks, use streaming subtraction for signs.
    groups = {}
    for k in (3, 4, 5):
        groups[str(k)] = [(list(range(i, min(i+k, len(x)))), i+k <= len(x))
                          for i in range(0, len(x), k)]
    native = []
    p = -2
    for length in lengths:
        native.append((list(range(max(0, p), p+length)), length == max(lengths)))
        p += length
    assert p == len(x)
    flat = []
    for key in keys:
        pieces = key.split(".")
        which, mode = pieces[0], pieces[-1]
        r = int(pieces[1]) if which.isdigit() else (0 if which == "first" else -1)
        ix = [chunk[r] for chunk, full in groups.get(which, native)
              if (full or mode == "all") and len(chunk) > r]
        if order is not None:
            ix = sorted(map(order.__getitem__, ix))
        total = signed = 0
        for i in reversed(ix):
            total += x[i]
            signed = x[i] - signed
        flat.extend((len(ix) % 83, total % 83, signed % 83))
    return flat


def plants():
    # Separate arithmetic from target generation. Every selector, both targets.
    widths = [[26, 26, 26, r] for r in range(1, 10)]
    xs = [[(j*j + 19*j + 7*i) % 83 for j in range(sum(w)-2)] for i,w in enumerate(widths)]
    keys = list(masks(widths[0]))
    pred = [predictions(x, masks(w)) for x,w in zip(xs,widths)]
    ref = [alternative(x, w, keys) for x,w in zip(xs,widths)]
    for i in range(84):
        for t in range(2):
            fake = [[12, 34] for _ in xs]
            for a, b in zip(fake,ref):
                a[t] = b[i]
            assert (i,t) in eliminate(pred, fake)[-1]
            fake[7][t] = (fake[7][t] + 1) % 83
            trace = eliminate(pred, fake)
            assert (i,t) in trace[6] and (i,t) not in trace[7]
    return 168


def run():
    start = time.perf_counter()
    report = {"plants_and_corruptions": plants()}
    panels, chart, xs, widths, targets = load()
    mm = [masks(w) for w in widths]
    keys = list(mm[0])
    labels = [k+"."+s for k in keys for s in STATS]
    fixed, = {t[1] for t in targets}
    phys, sizes, heads = physical(panels, chart)
    assert (phys,sizes,heads) == (xs,widths,targets)
    report.update(widths=widths, chart=chart, targets=targets, seed=SEED)
    gen = random.Random(SEED)
    for mode in ("eyes", "rank", "position"):
        hist = Counter()
        for rep in range(1 if mode == "eyes" else 999):
            ys = xs
            orders = [None]*9
            if mode == "rank":
                perm = [i for i in range(83) if i != fixed]
                gen.shuffle(perm)
                perm.insert(fixed, fixed)
                ys = [[perm[v] for v in x] for x in xs]
            if mode == "position":
                orders = [list(range(len(x))) for x in xs]
                for order in orders:
                    gen.shuffle(order)
            pred = [predictions(y,m,o) for y,m,o in zip(ys,mm,orders)]
            trace = eliminate(pred, targets)
            check = [alternative(y,w,keys,o) for y,w,o in zip(ys,sizes,orders)]
            assert check == pred
            stops = {(i,t): next((j for j in range(9) if check[j][i] != heads[j][t]),9)
                     for i in range(84) for t in range(2)}
            assert all(set(row) == {key for key,v in stops.items() if v > j}
                       for j,row in enumerate(trace))
            if mode == "eyes":
                report["predictions"] = {label: [row[i] for row in pred]
                                         for i,label in enumerate(labels)}
                report["survivors_by_prefix"] = [
                    [labels[i]+(".c0" if t == 0 else ".head") for i,t in row] for row in trace]
            hist[tuple(sum(i%3 != 0 for i,t in row) for row in trace)] += 1
        report[mode] = [{"variable_survivors": k, "frequency": v} for k,v in sorted(hist.items())]
    report["seconds"] = time.perf_counter()-start
    (OUT / "screen.json").write_text(json.dumps(report,indent=2)+"\n")
    del report["predictions"], report["chart"]
    print(report)


if __name__ == "__main__":
    run()
