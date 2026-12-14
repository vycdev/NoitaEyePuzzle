"""W694, primary diagonal scan and two fixed randomization tests. Run with -B."""
from collections import Counter
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import random
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W694"
DATA = ROOT / "data/derived"
sys.path.insert(0, str(ROOT / "scripts/work/W679"))
import w679

IDS = w679.LAB
LABELS = w679.D[74:]
PAIRS = list(combinations(range(9), 2))
COLS = ["either2", "other2", "either3", "other3"]
CUT = 26
SEED = 69420261214


def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def inputs():
    source = json.loads((DATA / "messages.json").read_text())["messages"]
    wires = []
    for i, name in enumerate(w679.NAMES):
        m = source[name]
        v = m["values"]
        assert m["engine_id"] == i and v[0] == LABELS[i]
        assert min(v) >= 0 and max(v) < 83
        wires.append(v[CUT:])
    return wires


def diagonal(a, b):
    """Emit zero-based exit indices and run length within these slices."""
    for shift in range(1-len(b), len(a)):
        i, j = max(shift, 0), max(-shift, 0)
        run = 0
        while i < len(a) and j < len(b):
            if a[i] == b[j]:
                run += 1
            else:
                if run >= 2:
                    yield i, j, run
                run = 0
            i += 1
            j += 1


def scan(wires):
    return sorted((a, b, x, y, length, wires[a][x], wires[b][y])
                  for a, b in PAIRS for x, y, length in diagonal(wires[a], wires[b]))


def sides(records, minimum):
    for a, b, x, y, length, u, v in records:
        if length >= minimum:
            yield a, x, b, u
            yield b, y, a, v


def summary(records, labels):
    out = {}
    for length in (2, 3):
        pool = list(sides(records, length))
        multiplicities = Counter((a, x) for a, x, _, _ in pool)
        runs = [r[4] for r in records if r[4] >= length]
        section = dict(forks=len(runs), lengths=dict(sorted(Counter(runs).items())),
                       incidences=len(pool), physical=len(multiplicities),
                       uses=dict(sorted(Counter(multiplicities.values()).items())))
        for col in ("either", "other"):
            hits = [(a, x, b) for a, x, b, u in pool
                    if u == labels[b] or (col == "either" and u == labels[a])]
            section[col] = dict(score=len(hits), physical=len({(a, x) for a, x, b in hits}),
                                pairs=len({tuple(sorted((a, b))) for a, x, b in hits}))
        out[str(length)] = section
    return out


def weights(records):
    # Each hit asks for a particular label at one panel. Distinct labels
    # make the sum of own and partner indicators exactly the either statistic.
    w = np.zeros((9, 83, 4), dtype=np.int32)
    for k in (0, 1):
        for a, x, b, u in sides(records, k+2):
            w[b, u, 2*k:2*k+2] += 1
            w[a, u, 2*k] += 1
    return w


def score(w, ids):
    assert ids.shape[1] == 9
    totals = np.zeros((len(ids), 4), dtype=np.int32)
    for row in range(9):
        totals += w[row, ids[:, row]]
    return totals


def samples(labels):
    rng = random.Random(SEED)
    return {"order": np.array(list(permutations(labels)), dtype=np.uint8),
            "tuple": np.array([rng.sample(range(83), 9) for _ in range(19999)], dtype=np.uint8)}


def holm(p):
    seq = sorted(p, key=p.get)
    running = 0.
    adjusted = {}
    for rank, key in enumerate(seq):
        running = max(running, (len(seq)-rank)*p[key])
        adjusted[key] = min(1., running)
    return adjusted


def test(records, labels, draws):
    sums = summary(records, labels)
    w = weights(records)
    obs = score(w, np.array([labels]))[0].tolist()
    assert obs == [sums[c[-1]][c[:-1]]["score"] for c in COLS]
    nulls, raw = {}, {}
    for kind, ids in draws.items():
        values = score(w, ids)
        offset = int(kind == "tuple")
        if not offset:
            assert values[0].tolist() == obs
        rows = {}
        for j, c in enumerate(COLS):
            ht = np.bincount(values[:, j]).tolist()
            tail = sum(ht[obs[j]:])
            p = (tail+offset)/(len(ids)+offset)
            raw[kind+"_"+c] = p
            rows[c] = dict(observed=obs[j], histogram_from_zero=ht, mean=float(values[:, j].mean()),
                           ge=tail, n=len(ids), p=p)
        nulls[kind] = rows
    adj = holm(raw)
    passed = [c for c in COLS if all(adj[k+"_"+c] <= .01 for k in draws)
              and sums[c[-1]][c[:-1]]["pairs"] >= 3]
    return dict(counts=sums, nulls=nulls, holm=adj, passed=passed)


def planted():
    # One unique shared triple per edge of a cycle, followed by opposite IDs.
    pool = sorted(set(range(83))-set(LABELS))
    wires = [[] for _ in IDS]
    for i in range(9):
        j = (i+1) % 9
        triple = pool[3*i:3*i+3]
        wires[i] += triple + [LABELS[j]]
        wires[j] += triple + [LABELS[i]]
    return wires


def controls(draws):
    plant = scan(planted())
    result = test(plant, LABELS, draws)
    assert len(plant) == 9 and result["passed"] == COLS
    assert all(r[4] == 3 for r in plant)
    assert all(v["observed"] == 18 for v in result["nulls"]["order"].values())
    for col in COLS:
        assert result["nulls"]["order"][col]["ge"] == 1
    # Move IDs alone by a fixed derangement avoiding both neighbours.
    wrong = LABELS[4:]+LABELS[:4]
    shuffled = test(plant, wrong, samples(wrong))
    assert not shuffled["passed"]
    assert all(v["observed"] == 0 for v in shuffled["nulls"]["order"].values())
    return dict(sibling=result, shifted_ids=shuffled)


if __name__ == "__main__":
    start = time.perf_counter()
    draws = samples(LABELS)
    ctrl = controls(draws)
    write("plants.json", ctrl)
    t = time.perf_counter()
    wires = inputs()
    records = scan(wires)
    result = test(records, LABELS, draws)
    assert len(set(r[:4] for r in records)) == len(records)
    result.update(labels=LABELS, ids=IDS, retained=list(map(len, wires)), seed=SEED,
                  samples_sha256={k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in draws.items()},
                  record_fields="panel i, panel j, exit ci, exit cj, length, glyph i, glyph j (zero-based original)",
                  records=[[i, j, x+CUT, y+CUT, n, u, v] for i, j, x, y, n, u, v in records],
                  pairs={IDS[i]+"-"+IDS[j]: summary([r for r in records if r[:2] == (i, j)], LABELS)
                         for i, j in PAIRS})
    result["seconds"] = dict(controls_and_draws=t-start, primary=time.perf_counter()-t)
    write("primary.json", result)
    print(json.dumps({k: v for k, v in result.items() if k not in ("records", "pairs")}, indent=2))
