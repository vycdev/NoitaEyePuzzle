"""Replay the pair graph change and compare geometry-matched thinning masks."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import random
from time import perf_counter

from edge_plants import LENGTHS, SPLIT, TEST, TRAIN, geometry, positions
from phase import distance_histogram, equal_distances
from primary import digest, utc, write, write_row
from replay import eye_packet


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W172"
BULK = ROOT / "generated/work_W172"
DRAW_COUNT = 399
SEED = "W172|placement|"
GRAPHS = {"holdout": tuple(combinations(TEST, 2)), "transfer": tuple(product(TRAIN, TEST))}
MASKS = ("original", "terminal", "guard4", "guard8")
REGIONS = ("pooled", "early", "late", "cross")
LAWS = ("rotate_flags", "fixed_physical_residues")


def sub(left, right):
    return tuple(a - b for a, b in zip(left, right))


def counts_from_distances(packet, cells, pairs):
    equal = equal_distances(packet, cells, pairs)
    total = distance_histogram(cells, pairs)
    return (sum(equal), sum(total), sum(equal[::17]), sum(total[::17]), sum(equal[::34]), sum(total[::34]))


def region(cells, late):
    return tuple(tuple(t for t in row if (t >= SPLIT) == late) for row in cells)


def graphs_and_regions(packet, cells):
    early, late = (region(cells, x) for x in (False, True))
    results = {}
    for graph, pairs in GRAPHS.items():
        all_pairs, early_pairs, late_pairs = (counts_from_distances(packet, part, pairs)
                                               for part in (cells, early, late))
        cross = sub(sub(all_pairs, early_pairs), late_pairs)
        assert min(cross) >= 0
        results[graph] = dict(zip(REGIONS, (all_pairs, early_pairs, late_pairs, cross)))
    return results


def direct_replay(packet, cells, counts):
    for graph, pairs in GRAPHS.items():
        result = {part: [0] * 6 for part in REGIONS}
        for b, other in pairs:
            for t, u in product(cells[b], cells[other]):
                eq = packet[b][t] == packet[other][u]
                same17 = t % 17 == u % 17
                same34 = t % 34 == u % 34
                part = ("late" if t >= SPLIT else "early") if (t >= SPLIT) == (u >= SPLIT) else "cross"
                for which in ("pooled", part):
                    for i, indicator in enumerate((eq, 1, eq and same17, same17, eq and same34, same34)):
                        result[which][i] += indicator
        assert counts[graph] == {k: tuple(v) for k, v in result.items()}


def statistics(counts):
    e, n, e17, n17, e34, n34 = counts
    excess = Fraction(e17, n17) - Fraction(e, n) if n17 else None
    harmonic = Fraction(e34, n34) - Fraction(e17 - e34, n17 - n34) if n17 > n34 > 0 else None
    return {"period17_excess": excess, "harmonic": harmonic}


class PlacementLaw:
    def __init__(self, base, retained):
        half_groups = defaultdict(list)
        phase_groups = defaultdict(list)
        self.observed = retained
        self.kept = tuple(map(set, retained))
        for b, row in enumerate(base):
            for t in row:
                half_groups[b, t >= SPLIT].append(t)
                phase_groups[b, t >= SPLIT, t % 34].append(t)
        self.rotation = []
        for (b, _), cells in half_groups.items():
            flags = tuple(t in self.kept[b] for t in cells)
            self.rotation.append((b, cells, flags))
        self.phase_groups = [(b, cells, sum(t in self.kept[b] for t in cells))
                             for (b, _, _), cells in phase_groups.items()]
        self.rotating_support = prod(len({flags[i:] + flags[:i] for i in range(len(flags))})
                                     for _, _, flags in self.rotation)
        self.residue_support = prod(comb(len(cells), number) for _, cells, number in self.phase_groups)

    def draw(self, law, rng):
        selected = [[] for _ in LENGTHS]
        if law == "rotate_flags":
            for b, row, flags in self.rotation:
                offset = rng.randrange(len(flags))
                rotated = flags[offset:] + flags[:offset]
                selected[b].extend(t for t, keep in zip(row, rotated) if keep)
        else:
            for b, row, number in self.phase_groups:
                selected[b].extend(rng.sample(row, number))
        cells = tuple(tuple(sorted(row)) for row in selected)
        assert margins(cells) == margins(self.observed)
        if law == "fixed_physical_residues":
            assert margins(cells, 34) == margins(self.observed, 34)
        return cells


def margins(cells, modulus=1):
    return Counter((b, t >= SPLIT, t % modulus) for b, row in enumerate(cells) for t in row)


def unpack_primary(values):
    e17, n17, e, n = values["17"]
    e34, n34, other_e, other_n = values["34"]
    assert (e, n) == (other_e, other_n)
    return e, n, e17, n17, e34, n34


def audit_primary(observed, primary):
    assert observed["original"]["holdout"]["pooled"][:4] == (25, 2119, 8, 137)
    assert observed["original"]["holdout"]["early"][:4] == (9, 446, 6, 35)
    assert observed["original"]["holdout"]["late"][:4] == (5, 613, 2, 35)
    for width in (4, 8):
        original = primary["tests"][str(width)]
        for part in ("pooled", "early", "late"):
            expected = original["observed"] if part == "pooled" else original["regional_counts"][part]
            assert observed[f"guard{width}"]["transfer"][part] == unpack_primary(expected)


def compare_to_placements(packet, base, cells, observed, width, observed_rows, data):
    sampler = PlacementLaw(base, cells)
    summaries = {}
    for law in LAWS:
        rng = random.Random(f"{SEED}{width}|{law}")
        values = {graph: defaultdict(list) for graph in GRAPHS}
        changes = {graph: [] for graph in ("all", "holdout")}
        distinct = set()
        for draw in range(DRAW_COUNT):
            alternative = sampler.draw(law, rng)
            distinct.add(alternative)
            comparison = graphs_and_regions(packet, alternative)
            if law == "fixed_physical_residues":
                assert all(comparison[graph][part][1::2] == observed_rows[graph][part][1::2]
                           for graph in GRAPHS for part in REGIONS)
            if draw in (0, 198, 398):
                direct_replay(packet, alternative, comparison)
            moved = [len(set(a) - set(b)) for a, b in zip(alternative, cells)]
            changes["all"].append(sum(moved))
            changes["holdout"].append(sum(moved[b] for b in TEST))
            for graph in GRAPHS:
                stats = statistics(comparison[graph]["pooled"])
                for name, value in stats.items():
                    if value is not None:
                        values[graph][name].append(value)
            write_row(data, {"guard": width, "law": law, "draw": draw, "rows": comparison, "moves": moved})
        ranks = {}
        for graph in GRAPHS:
            ranks[graph] = {}
            for statistic, target in observed[graph].items():
                finite = values[graph][statistic]
                if target is None or not finite:
                    ranks[graph][statistic] = None
                    continue
                ranks[graph][statistic] = {"target": str(target), "finite": len(finite),
                                           "null_min": str(min(finite)), "null_max": str(max(finite)),
                                           "upper_rank": 1 + sum(value >= target for value in finite),
                                           "lower_rank": 1 + sum(value <= target for value in finite)}
        summaries[law] = {"support": (sampler.rotating_support if law == "rotate_flags" else sampler.residue_support),
                          "distinct": len(distinct), "ranks": ranks,
                          "moved_ranges": {key: (min(number), max(number)) for key, number in changes.items()}}
    return summaries


def main():
    start, clock = utc(), perf_counter()
    note = ROOT / "notes/work/WORK_W172.md"
    protocol = note.read_text().split("### Follow-up A", 1)[1].split("\n#", 1)[0].strip()
    primary = json.loads((OUT / "eye.json").read_text())
    base_runs, _, guarded = geometry()
    raw = positions(base_runs)
    terminal = tuple(tuple(t for t in row if t != length - 1) for row, length in zip(raw, LENGTHS))
    masks = dict(zip(MASKS, (raw, terminal, guarded[4], guarded[8])))
    packet, physical = eye_packet(base_runs)
    observed = {}
    for name, cells in masks.items():
        observed[name] = graphs_and_regions(packet, cells)
        direct_replay(packet, cells, observed[name])
    audit_primary(observed, primary)
    attrition = {f"{a}_to_{b}": {graph: {part: sub(observed[a][graph][part], observed[b][graph][part])
                                      for part in REGIONS} for graph in GRAPHS}
                 for a, b in zip(MASKS, MASKS[1:])}
    raw_path = BULK / "placement_counts.jsonl"
    results = {}
    with raw_path.open("x") as data:
        for width, cells in guarded.items():
            observed_rows = observed[f"guard{width}"]
            contrasts = {graph: statistics(observed_rows[graph]["pooled"]) for graph in GRAPHS}
            results[width] = compare_to_placements(packet, terminal, cells, contrasts, width, observed_rows, data)
    write(OUT / "placement.json", {"utc_start": start, "utc_end": utc(), "seconds": perf_counter() - clock,
                                  "script_sha256": digest(Path(__file__)),
                                  "protocol_sha256": sha256(protocol.encode()).hexdigest(),
                                  "count_order": ("equal_all", "all", "equal17", "same17", "equal34", "same34"),
                                  "observed": observed, "attrition": attrition, "physical": physical,
                                  "references": results, "bulk": {"sha256": digest(raw_path),
                                                                 "bytes": raw_path.stat().st_size}})
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
