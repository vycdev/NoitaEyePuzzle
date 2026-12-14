"""Run compiled W694 physical intervention experiment, audit packets, save aggregate."""
from collections import Counter
import hashlib
from math import sqrt
import subprocess
import sys
import time

import numpy as np

import forks


def wilson(passed, n):
    if not n:
        return None
    z = 1.959963984540054
    center = (passed+z*z/2)/(n+z*z)
    err = z*sqrt(passed*(1-passed/n)+z*z/4)/(n+z*z)
    return [max(0., center-err), min(1., center+err)]


def verify(lines, draws, wires):
    bases = {}
    counts = Counter()
    cells = 0
    while True:
        line = next(lines).split()
        if line[0] == "T":
            return counts, cells, line
        _, rep, label, dose = line[:4]
        dose = int(dose)
        edits, sites, nf, nlong, mask, *numeric = map(int, line[4:])
        v = [list(map(int, next(lines).split())) for _ in range(9)]
        if label == "base":
            assert list(map(len, v)) == list(map(len, wires))
            mapping = set(zip(sum(wires, []), sum(v, []), strict=True))
            assert len({i for i, j in mapping}) == len({j for i, j in mapping}) == len(mapping)
            bases[rep] = v
        assert all(x != y for row in v for x, y in zip(row, row[1:]))
        changed = {(i, j) for i, row in enumerate(v) for j, u in enumerate(row) if bases[rep][i][j] != u}
        assert len(changed) == edits
        touched = set()
        for _ in range(dose):
            a, b, x, y, n, flags, own = map(int, next(lines).split())
            assert v[a][x] != v[b][y] and v[a][x-n:x] == v[b][y-n:y]
            assert bases[rep][a][x-n:x] == bases[rep][b][y-n:y]
            assert n >= (3 if label.startswith("long") else 2)
            assert (flags == 3) == label.endswith("both")
            if label != "mixed":
                assert own == int(label == "own")
            if flags & 1:
                assert v[a][x] == forks.LABELS[a if own else b]
                touched.add((a, x))
            if flags & 2:
                assert v[b][y] == forks.LABELS[b if own else a]
                touched.add((b, y))
        assert changed <= touched and len(touched) == sites
        recs = forks.scan(v)
        oracle = forks.test(recs, forks.LABELS, draws)
        assert [nf, nlong] == [oracle["counts"][k]["forks"] for k in ("2", "3")]
        assert sum(1 << i for i, c in enumerate(forks.COLS) if c in oracle["passed"]) == mask
        expected = [oracle["counts"][c[-1]][c[:-1]][key] for key in ["score", "pairs"] for c in forks.COLS]
        expected += [oracle["nulls"][k][c]["ge"] for k in ["order", "tuple"] for c in forks.COLS]
        assert expected == numeric
        counts[label] += 1
        cells += len(numeric)


def main(first, end):
    tic = time.perf_counter()
    draws = forks.samples(forks.LABELS)
    wires = forks.inputs()
    buf = [" ".join(map(str, forks.LABELS))]
    buf.extend(" ".join(map(str, [len(v)]+v)) for v in wires)
    buf.extend(" ".join(map(str, row)) for row in draws["tuple"].tolist())
    packet = ("\n".join(buf)+"\n").encode()
    binary = forks.ROOT / "generated/work_W694/power"
    result = subprocess.run([binary, str(first), str(end)], input=packet, stdout=subprocess.PIPE, check=True)
    mid = time.perf_counter()
    it = iter(result.stdout.decode().splitlines())
    counts, cells, row = verify(it, draws, wires)
    tables = {}
    for fields in [row]+[l.split() for l in it]:
        assert fields[0] == "T"
        name, dose = fields[1:3]
        n, passed, both, low, nf, longer, edited, marked, *rest = map(int, fields[3:])
        assert 0 <= passed <= both <= n <= end-first
        denom = max(1, n)
        vals = dict(reached=n, missed=end-first-n, passed=passed, both_before_pair_rule=both,
                    detection=passed/n if n else None, wilson95=wilson(passed, n), low=low,
                    mean_forks=nf/denom, mean_long=longer/denom, mean_changed=edited/denom,
                    mean_marked=marked/denom, hits_sum=rest[:4], pairs_sum=rest[4:8], by_col=rest[8:])
        tables.setdefault(name, {})[dose] = vals
    assert len(tables) == 7 and sum(map(len, tables.values())) == 61
    tests = sum(d["reached"] for col in tables.values() for d in col.values())
    out = dict(replicates=[first, end], seed_offset=69420261214,
               packet_sha256=hashlib.sha256(packet).hexdigest(),
               stdout_sha256=hashlib.sha256(result.stdout).hexdigest(), cols=forks.COLS,
               tests=tests, audit_by_law=counts, audit_values=cells, results=tables,
               seconds={"run_and_packet": mid-tic, "verify": time.perf_counter()-mid})
    for key, series in tables.items():
        print(key, "dose/reached/pass/low", " ".join(
            f"{d}/{v['reached']}/{v['passed']}/{v['low']}" for d, v in series.items()))
    print(tests, counts, cells, out["seconds"])
    if first == 0 and end == 4096:
        forks.write("power.json", out)


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
