"""Finite validity checks for the all-position edit geometry arguments."""

import time
from collections import Counter
from itertools import combinations, product
from runpy import run_path

from common import ARMS, CORE, HERE, RESULTS, no_doubles, record, save, utc
from score import classify
from boundary import edit_pairings, insert_arrows


def graph_cover(unchanged, rank, inner):
    eligible = set(range(rank, rank + inner))
    for (i, (a, b)), (j, (p, q)) in combinations(enumerate(unchanged), 2):
        if (a == p) != (b == q):
            eligible.intersection_update((i, j))
    return {i - rank for i in eligible}


def reduced(inner, width, coordinates):
    extent = inner + width
    states = Counter()
    words = [x for x in product(range(3), repeat=extent) if no_doubles(x)]
    pairings = {}
    for kind, at in [("none", None)] + [(kind, at) for kind in ARMS[:3] for at in range(inner)]:
        cells = tuple(coordinates(kind, at, extent))
        assert cells == edit_pairings(kind, at, extent)
        pairings[kind, at] = cells
    for a, b in product(words, repeat=2):
        by_candidate = {
            key: ([(a[i], b[j]) for i, j in cells],
                  {(a[i], b[j]) for i, j in cells if min(i, j) >= inner})
            for key, cells in pairings.items()
        }
        collinear_outer = set(zip(a[inner:], b[inner:]))
        for rank in range(4):
            fixed = [(i, i) for i in range(rank)]
            fixed_set = set(fixed)
            map_ = insert_arrows(fixed)
            supported = [(kind, at) for (kind, at), (trace, outer) in by_candidate.items()
                         if len(fixed_set & outer) >= 2 and insert_arrows(trace, *map_) is not None]
            types = {kind for kind, _ in supported}
            phases = {"insertion", "deletion"} & types
            assert not (types & {"none", "substitution"} and phases)
            if len(phases) == 2:
                for flank in (a[inner:], b[inner:]):
                    assert len(set(flank)) == 2 and flank[:-2] == flank[2:]
                states["both_shifts"] += 1
            if len(collinear_outer & fixed_set) >= 2:
                possible = graph_cover(fixed + list(zip(a, b)), rank, inner)
                assert possible == {at for kind, at in supported if kind == "substitution"}
                states["graph_cover_checks"] += 1
            if types == {"substitution"}:
                assert 1 <= len(supported) <= 2
                states["substitution_only"] += 1
                states["substitution_two_positions"] += len(supported) == 2
            states["core_and_flank_pairs"] += 1
            states["menu_checks"] += len(pairings)
    return states


def explicit():
    core = list(range(29)) + [3, 5, 7]
    assert len(core) == CORE
    opposite = [i % 2 for i in range(24)]
    both = {"bodies": [core + opposite, core + [1 - glyph for glyph in opposite]], "starts": [0, 0]}
    clean = list(range(24))
    substituted = clean.copy()
    substituted[2] = 28
    defect = {"bodies": [core + clean, core + substituted], "starts": [0, 0]}
    shared = {"bodies": [core + clean, core + clean], "starts": [0, 0]}
    out = {}
    for name, packet, expect in (
            ("both_shifts", both, ["deletion", "insertion"]),
            ("unique_substitution", defect, ["substitution"]),
            ("unchanged", shared, ["none", "substitution"])):
        assert all(no_doubles(message) for message in packet["bodies"])
        scored = classify(packet, 16)
        assert scored["types"] == expect
        out[name] = {"packet": packet, "survivors": [[r["kind"], r["site"]] for r in scored["rows"]
                                                     if r["status"] == "supported"]}
    assert out["unique_substitution"]["survivors"] == [["substitution", 2]]
    return out


def main():
    start_utc, started = utc(), time.perf_counter()
    literal = run_path(str(HERE / "replay.py"))
    result = {"reduced": {n: reduced(n, 4, literal["coordinates"]) for n in (2, 3)},
              "examples": explicit(), "code": record(HERE / "geometry.py"), "start_utc": start_utc,
              "end_utc": utc(), "seconds": time.perf_counter() - started}
    save(RESULTS / "geometry.json", result)
    print({"reduced": result["reduced"], "examples": {
        k: v["survivors"] for k, v in result["examples"].items()}, "seconds": result["seconds"]})


if __name__ == "__main__":
    main()
