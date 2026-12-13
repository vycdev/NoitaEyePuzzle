"""Small standalone W612 certificate. Run python3 -B scripts/work/W612/short_proof.py."""
from collections import Counter
import csv
import json
from pathlib import Path
import time

start = time.monotonic()
root = Path(__file__).resolve().parents[3]
data = json.loads((root / "data/derived/messages.json").read_text())["messages"]
names = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
columns = {key: [] for key in data}
with (root / "data/derived/trigrams.csv").open() as f:
    for row in csv.DictReader(f):
        stream = columns[row["message"]]
        assert int(row["index"]) == len(stream)
        assert int(row["digits_base5"], 5) == int(row["value"])
        stream.append(int(row["value"]))

bodies = {}
for key, raw in columns.items():
    assert raw == data[key]["values"] and raw[1] == 66
    bodies[key[0].upper() + key[-1]] = raw[1:]
assert list(bodies) == names and set().union(*map(set, bodies.values())) == set(range(83))

atlas = json.loads((root / "results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())
sparse = json.loads((root / "results/work/W595/strict_list.json").read_text())["covers"]
record = json.loads((root / "results/work/W612/sparse.json").read_text())
assert len(sparse) == 48 and len(atlas["rows"]) == 18

# If two signs share a double-stock pool, observing 0 or 1 of one sign
# rules out a full refill, leaving at most two partial ends (2 + 2).
# The very same witness works even without the initial 66.
for i, core in enumerate(atlas["rows"]):
    legs = [bodies[n][a:b] for n, (a, b) in zip(core["bodies"], core["coordinates"])]
    assert len(legs[0]) == len(legs[1])
    panel = "W1" if i else "E3"
    w = bodies[panel]
    j, x, y = next((j, x, y) for j, (x, y) in enumerate(zip(*legs))
                   if all(min(u.count(x), u.count(y)) <= 1 and
                          max(u.count(x), u.count(y)) >= 5 for u in [w, w[1:]]))
    print(core["id"], j, x, y, panel, w.count(x), w.count(y))
    for k, cover in enumerate(sparse):
        diffs = [h for h, (a, b) in enumerate(zip(*legs))
                 if not any(a in pool and b in pool for pool in cover)]
        assert j in diffs and diffs == record["offsets"][k][i]

# Starting from the stored cuts, consume each projected stock by slices.
for k, cover in enumerate(sparse):
    assert len(cover) == 27 and sorted(sum(cover, [])) == list(range(83))
    for h, pool in enumerate(cover):
        tickets = 1 if h < 24 else 2
        assert 1 <= len(pool) <= 5
        width = tickets * len(pool)
        for index, w in enumerate(bodies.values()):
            cut = record["cuts"][k][h][index]
            assert 0 <= cut < width
            seq = [x for x in w if x in pool]
            for a in range(-cut, len(seq), width):
                fragment = seq[max(a, 0):a + width]
                assert all(n <= tickets for n in Counter(fragment).values())
print("All 18 blocked, 864 vectors and 11664 cuts verified.", time.monotonic() - start)
