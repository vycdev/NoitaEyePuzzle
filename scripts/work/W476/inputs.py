"""E and A with physical reconstruction from W452."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W476"
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/work/W452")]
from corpus import load, NAMES
from screen import PANELS, atlas_mask, ATLAS_PATH, CSV_PATH, physical_trigrams


def inputs():
    source = load()
    with CSV_PATH.open() as f:
        csv_rows = list(csv.DictReader(f))
    bodies, frames = [], []
    for name in NAMES:
        rec = source[name]
        cells = physical_trigrams(rec["rows"])
        tab = [row for row in csv_rows if row["message"] == name]
        assert len(tab) == len(cells) == len(rec["trigrams"]) == len(rec["values"])
        for i, (row, (v, coords, digits), tri) in enumerate(zip(tab, cells, rec["trigrams"])):
            assert int(row["index"]) == i == tri["index"]
            assert int(row["value"]) == v == tri["value"] == rec["values"][i]
            assert row["digits_base5"] == digits == "".join(map(str, tri["digits"]))
            assert coords == tuple(map(tuple, tri["coordinates"]))
            assert row["type"] == tri["type"] == ("up" if i % 2 == 0 else "down")
            assert int(row["row_pair"]) == tri["row_pair"] == coords[0][0]//2
        frames.append((*map(int, cells[0][2]), cells[0][0]))
        assert cells[1][0] == 66
        bodies.append(rec["values"][1:])
    assert len(csv_rows) == 1036 and sum(map(len, bodies)) == 1027
    chart = sorted(set().union(*bodies))
    assert len(chart) == 83
    ranks = [[chart.index(v) for v in b] for b in bodies]
    _, masks = atlas_mask(bodies)
    rows = json.loads(ATLAS_PATH.read_text())["rows"]
    windows = []
    for p,b,m in zip(PANELS, bodies, masks):
        free = [t for t in range(24,len(b)) if not any(
            lo <= t < hi for r in rows for q,(lo,hi) in zip(r["bodies"], r["coordinates"]) if p==q)]
        assert free == sorted(set(range(24,len(b))) - m)
        windows.append([[t for t in free if t<60],[t for t in free if t>=60]])
    return frames,ranks,windows


if __name__ == "__main__":
    f,b,w = inputs()
    for i,p in enumerate(PANELS):
        print(p, f[i], len(b[i]), list(map(len,w[i])))
