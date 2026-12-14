"""Independent W694 replay from CSV and physical rows, backward from each exit."""
import csv
from collections import Counter
import hashlib
from itertools import product, permutations
import json
from pathlib import Path
import random
import time

import numpy as np
import forks

ROOT = Path(__file__).resolve().parents[3]
RESULT = ROOT / "results/work/W694"


def reparse():
    names = [s + str(i) for i in range(1, 6) for s in ["east", "west"]][:9]
    short = [n[0].upper()+n[-1] for n in names]
    files = [ROOT / "data/derived" / f for f in ("messages.json", "trigrams.csv")]
    panels = json.loads(files[0].read_text())["messages"]
    wires = {n: [] for n in names}
    with files[1].open() as f:
        for record in csv.DictReader(f):
            v = wires[record["message"]]
            assert int(record["index"]) == len(v)
            val = int(record["digits_base5"], 5)
            assert val == int(record["value"])
            v.append((val, int(record["row_pair"]), record["type"]))
    for n in names:
        rows = panels[n]["rows"]
        parsed = []
        for rp, (upper, lower) in enumerate(zip(rows[::2], rows[1::2], strict=True)):
            assert (len(upper) + len(lower)) % 3 == 0
            for index in range((len(upper)+len(lower))//3):
                k = (index//2)*3
                if index % 2:
                    digits = lower[k+2], lower[k+1], upper[k+2]
                    direction = "down"
                else:
                    digits = upper[k], upper[k+1], lower[k]
                    direction = "up"
                parsed.append((sum(d * 5**i for i, d in enumerate(reversed(digits))), rp, direction))
        assert parsed == wires[n] and [t[0] for t in parsed] == panels[n]["values"]
    values = [[t[0] for t in wires[n]] for n in names]
    return (short, [v[0] for v in values], [v[26:] for v in values],
            {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files})


def suffix(a, b):
    for x in range(2, len(a)):
        for y in range(2, len(b)):
            if a[x] != b[y]:
                k = 0
                while k < min(x, y) and a[x-k-1] == b[y-k-1]:
                    k += 1
                if k >= 2:
                    yield x, y, k


def records(wires):
    return [(a, b, x, y, n, one[x], two[y])
            for a, one in enumerate(wires) for b, two in enumerate(wires)
            if a < b for x, y, n in suffix(one, two)]


def explicit(a, b):
    # Literal definition with both maximality conditions.
    for i in range(len(a)):
        for j in range(len(b)):
            if i and j and a[i-1] == b[j-1]:
                continue
            for n in range(2, min(len(a)-i, len(b)-j)):
                if a[i:i+n] == b[j:j+n] and a[i+n] != b[j+n]:
                    yield i+n, j+n, n


def tiny():
    strings = [s for n in range(7) for s in product(range(2), repeat=n)]
    count, forks_seen = 0, 0
    for a, b in product(strings, repeat=2):
        expect = sorted(explicit(a, b))
        assert sorted(forks.diagonal(a, b)) == list(suffix(a, b)) == expect
        count += 1
        forks_seen += len(expect)
    return dict(pairs=count, forks=forks_seen)


def literal_scores(rs, assignments):
    """Boolean memberships evaluated directly, no panel-weight summation."""
    out = np.zeros((len(assignments), 4), dtype=int)
    for i, j, x, y, n, u, v in rs:
        for panel, partner, val in [(i, j, u), (j, i, v)]:
            other = assignments[:, partner] == val
            either = (assignments[:, panel] == val) | other
            out[:, 0] += either
            out[:, 1] += other
            if n >= 3:
                out[:, 2] += either
                out[:, 3] += other
    return out


def check_counts(rs, lab, section):
    for k in (2, 3):
        part = section[str(k)]
        sub = [r for r in rs if r[4] >= k]
        assert len(sub) == part["forks"]
        for col in ["either", "other", None]:
            good = []
            for i, j, x, y, n, u, v in sub:
                if not col or u == lab[j] or (col == "either" and u == lab[i]):
                    good.append((i, x, (i, j)))
                if not col or v == lab[i] or (col == "either" and v == lab[j]):
                    good.append((j, y, (i, j)))
            cells = Counter(hit[:2] for hit in good)
            if col:
                assert part[col] == dict(score=len(good), physical=len(cells),
                                         pairs=len({hit[2] for hit in good}))
            else:
                assert part["physical"] == len(cells) and part["incidences"] == len(good)
                assert {str(i): v for i, v in Counter(cells.values()).items()} == part["uses"]


def check_nulls(rs, lab, primary):
    # Recreate the same list of IDs, count scores by direct comparisons.
    ids = np.asarray(list(permutations(lab)), dtype=np.uint8)
    gen = random.Random(69420261214)
    draws = np.array([gen.sample(range(83), k=9) for _ in range(19999)], dtype=np.uint8)
    assert np.all(np.diff(np.sort(draws, axis=1), axis=1) > 0)
    ps = {}
    receipt = {}
    for kind, choices in [("order", ids), ("tuple", draws)]:
        digest = hashlib.sha256(choices.tobytes()).hexdigest()
        assert primary["samples_sha256"][kind] == digest
        raw = literal_scores(rs, choices)
        assert np.array_equal(forks.score(forks.weights(rs), choices), raw)
        receipt[kind] = dict(rows=len(raw), cells=int(raw.size))
        for scores, key in zip(raw.T, ["either2", "other2", "either3", "other3"]):
            line = primary["nulls"][kind][key]
            if kind == "order":
                assert scores[0] == line["observed"]
            cnt = Counter(map(int, scores))
            assert [cnt[i] for i in range(max(cnt)+1)] == line["histogram_from_zero"]
            tail = int((scores >= line["observed"]).sum())
            extra = int(kind == "tuple")
            p = (tail+extra)/(len(scores)+extra)
            assert tail == line["ge"] and p == line["p"]
            ps[kind+"_"+key] = p
    for test, val in ps.items():
        adjusted = max(min(1., p*sum(t >= p for t in ps.values())) for p in ps.values() if p <= val)
        assert adjusted == primary["holm"][test]
    return receipt


def permutations_check(wires, labels, rs):
    rng = random.Random(69411)
    for _ in range(128):
        order = rng.sample(range(9), 9)
        relabel = rng.sample(range(83), 83)
        ws = [[relabel[v] for v in wires[i]] for i in order]
        sh = [relabel[labels[i]] for i in order]
        replayed = records(ws)
        assert forks.scan(ws) == replayed
        assert forks.summary(rs, labels) == forks.summary(replayed, sh)
    return 128


if __name__ == "__main__":
    start = time.perf_counter()
    out = {"tiny": tiny()}
    print(out)
    primary = json.loads((RESULT / "primary.json").read_text())
    short, lab, wires, out["sha256"] = reparse()
    assert primary["ids"] == short and primary["labels"] == lab
    rs = records(wires)
    assert [[i, j, x+26, y+26, n, u, v] for i, j, x, y, n, u, v in rs] == primary["records"]
    check_counts(rs, lab, primary["counts"])
    for a in range(9):
        for b in range(a+1, 9):
            check_counts([r for r in rs if r[:2] == (a, b)], lab,
                         primary["pairs"][short[a]+"-"+short[b]])
    out.update(verified_records=len(rs), verified_trigrams=sum(len(w)+26 for w in wires),
               nulls=check_nulls(rs, lab, primary), shuffled_panel_and_glyph_checks=permutations_check(wires, lab, rs))
    out["seconds"] = time.perf_counter()-start
    forks.write("replay.json", out)
    print(out)
