"""Freeze the published coordinate-only opening and copy layouts."""
from itertools import combinations

from ft1578_runtime import ROOT, pin, read, write
from wj1969_windows import equalities


OUT = ROOT / "results/windowcrib_2048_20261128"


def freeze():
    lane3 = ROOT.with_name("NoitaEyePuzzle-lane3")
    source = lane3 / "results/windowimply_2013_20261128/FREEZE.json"
    crosscheck = lane3 / "results/fixsize_2041_20261128/STAGE0.json"
    layout = read(source)["layout"]
    audit = read(crosscheck)
    windows = layout["windows"]
    lengths = layout["lengths"]
    opening = {(i, j): d for i, j, d in layout["opening_pairs"]}
    assert set(opening) == set(combinations(range(len(lengths)), 2))
    assert len(windows) == 18
    assert windows == [[*p] for row in audit["windows"]
                       for p in [(row["bodies"][0], row["starts"][0],
                                  row["bodies"][1], row["starts"][1], row["width"])]]
    for i, s, j, t, width in windows:
        assert opening[i, j] < min(s, t) and s != t
        assert s + width <= lengths[i] and t + width <= lengths[j]
    pairs = sorted(set(equalities(windows)))
    assert len(pairs) == audit["unique_pairs"] == audit["post_fork_pairs"] == 246
    result = {k: layout[k] for k in ("n", "lengths", "opening_pairs", "opening_tree", "windows")}
    result.update(cell_pairs=pairs, source=pin(source), crosscheck=pin(crosscheck),
                  index_convention="zero-based body and body clock, half-open spans")
    write(OUT / "GEOMETRY.json", result)


if __name__ == "__main__":
    freeze()
