"""Discover short registrations and score native cuts. Run with Python -B."""

import hashlib
import importlib.util
import json
import random
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W353"
GENERATED = ROOT / "generated/work_W353"
WIDTHS = (8, 12)
PREFIX = 24
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
INDEX = {panel: i for i, panel in enumerate(NAMES)}

# W344 also has a module named screen. Import its unchanged reader API under an alias.
legacy = importlib.util.spec_from_file_location("w344_screen", ROOT / "scripts/work/W344/screen.py")
w344 = importlib.util.module_from_spec(legacy)
sys.modules[legacy.name] = w344
legacy.loader.exec_module(w344)

sys.path.insert(0, str(ROOT / "scripts"))
from lag4_isomorph_precision import EulerSampler


@dataclass(frozen=True)
class Leg:
    donor: int
    start: int
    other: int
    width: int

    @property
    def end(self):
        return self.start + self.width


@dataclass(frozen=True)
class Component:
    start: int
    end: int
    legs: tuple
    donors: frozenset


def write_json(path, value):
    data = json.dumps(value, separators=(",", ":"), sort_keys=True).encode() + b"\n"
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def read_inputs():
    named_tapes, named_cuts = w344.read_csv()
    tapes = [named_tapes[p] for p in NAMES]
    cuts = [named_cuts[p] for p in NAMES]
    masks = [set(range(PREFIX)) for _ in NAMES]
    for row in w344.read_atlas():
        for panel, start in ((row.left, row.start), (row.right, row.other)):
            assert start + row.length <= len(tapes[INDEX[panel]])
            masks[INDEX[panel]].update(range(start, start + row.length))
    assert sum(map(len, tapes)) == 1027 and sum(map(len, cuts)) == 34
    assert sum(map(len, masks)) == 363 + 9 * PREFIX
    assert all(tape[0] == 66 and all(a != b for a, b in zip(tape, tape[1:])) for tape in tapes)
    return tapes, cuts, masks


def allowed_starts(length, occupied, width):
    starts = []
    last = -1
    for i in range(length):
        if i in occupied:
            last = i
        if i - last >= width:
            starts.append(i - width + 1)
    return starts


def starts_menu(lengths, masks):
    return {width: [allowed_starts(n, m, width) for n, m in zip(lengths, masks)]
            for width in WIDTHS}


def prefix_and_forecast(window):
    """Build the training partition, then query its immutable labels twice."""
    prefix_labels = {}
    prefix = tuple(prefix_labels.setdefault(x, len(prefix_labels)) for x in window[:-2])
    if len(prefix) - len(prefix_labels) < 2:
        return None, None
    return prefix, tuple(prefix_labels.get(x, -1) for x in window[-2:])


def discover(tapes, starts):
    rows = []
    audit = {}
    for width, menus in starts.items():
        indexes = []
        eligible = []
        for tape, menu in zip(tapes, menus):
            families = defaultdict(lambda: defaultdict(list))
            for start in menu:
                prefix, forecast = prefix_and_forecast(tape[start:start + width])
                if prefix is not None:
                    families[prefix][forecast].append(start)
            indexes.append(families)
            eligible.append([sum(map(len, forecasts.values())) for forecasts in families.values()])
        training_pairs, forced_opportunities, accepted = 0, 0, 0
        for a, b in combinations(range(len(tapes)), 2):
            left, right = indexes[a], indexes[b]
            for prefix in left.keys() & right.keys():
                source, target = left[prefix], right[prefix]
                n_src, n_dst = sum(map(len, source.values())), sum(map(len, target.values()))
                training_pairs += n_src * n_dst
                for forecast, source_starts in source.items():
                    if -1 in forecast:
                        continue
                    forced_opportunities += len(source_starts) * n_dst
                    for i in source_starts:
                        for j in target.get(forecast, ()):
                            rows.append((a, i, b, j, width))
                            accepted += 1
        audit[width] = {"start_counts": list(map(len, menus)),
                        "start_pairs": sum(len(a) * len(b) for a, b in combinations(menus, 2)),
                        "repeat_prefix_starts": [sum(counts) for counts in eligible],
                        "prefix_aligned": training_pairs, "forced_opportunities": forced_opportunities,
                        "registered": accepted}
    return sorted(rows), audit


def components(rows):
    incoming = [[] for _ in NAMES]
    for a, i, b, j, width in rows:
        incoming[a].append(Leg(b, i, j, width))
        incoming[b].append(Leg(a, j, i, width))
    output = []
    for legs in incoming:
        groups = []
        edge = -1
        for leg in sorted(legs, key=lambda x: (x.start, x.end, x.donor, x.other)):
            if leg.start >= edge:
                groups.append([])
            groups[-1].append(leg)
            edge = max(edge, leg.end)
        output.append([Component(group[0].start, max(leg.end for leg in group), tuple(group),
                                 frozenset(leg.donor for leg in group)) for group in groups])
    return output


def two_donors(flank, groups):
    return len(flank) >= 2 and len(set().union(*(groups[i].donors for i in flank))) >= 2


def deletion_ok(flanks, groups, protected):
    return all(two_donors([i for i in flank if i != deleted], groups)
               for flank in flanks for deleted in flank if deleted not in protected)


def donor_disjoint(legs):
    spans = sorted((leg.other, leg.other + leg.width) for leg in legs)
    return all(left[1] <= right[0] for left, right in zip(spans, spans[1:]))


def glyph_pairs(tapes, panel, leg, prefix_only=False):
    width = leg.width - 2 if prefix_only else leg.width
    return zip(tapes[panel][leg.start:leg.start + width],
               tapes[leg.donor][leg.other:leg.other + width])


def forecast(tapes, panel, leg, forward, inverse):
    observations = []
    conflict = False
    for offset, (x, y) in enumerate(glyph_pairs(tapes, panel, leg)):
        if x in forward:
            observations.append((offset, x, forward[x], y))
        if y in inverse and inverse[y] != x:
            conflict = True
    distinct = len({x for _, x, _, _ in observations})
    return distinct, observations, conflict


def best_witness(tapes, panel, groups, flanks):
    flank_donors = []
    for flank in flanks:
        inventory = defaultdict(list)
        for group in flank:
            for leg in groups[group].legs:
                inventory[leg.donor].append((group, leg))
        flank_donors.append(inventory)
    donor_possible = False
    had_confirmations = False
    had_conflict = False
    first = None
    same_offset = False
    for side in range(2):
        here, there = flank_donors[side], flank_donors[1 - side]
        for donor in sorted(here.keys() & there.keys()):
            if len({component for component, _ in here[donor]}) < 3:
                continue
            donor_possible = True
            for teacher, train in here[donor]:
                direct = dict(glyph_pairs(tapes, panel, train, True))
                reverse = {y: x for x, y in direct.items()}
                confirms = []
                for component, leg in here[donor]:
                    if component == teacher or not donor_disjoint((train, leg)):
                        continue
                    n, predictions, inverse_conflict = forecast(tapes, panel, leg, direct, reverse)
                    if n >= 2 and not inverse_conflict and all(x == y for _, _, x, y in predictions):
                        confirms.append((component, leg, predictions))
                for (u, a, fa), (v, b, fb) in combinations(confirms, 2):
                    if u == v or not donor_disjoint((a, b)):
                        continue
                    had_confirmations = True
                    for z, other in there[donor]:
                        legs = (train, a, b, other)
                        if not donor_disjoint(legs):
                            continue
                        n, fo, _ = forecast(tapes, panel, other, direct, reverse)
                        if n < 2 or not any(x != y for _, _, x, y in fo):
                            continue
                        had_conflict = True
                        if not deletion_ok(flanks, groups, {teacher, u, v, z}):
                            continue
                        offsets = [leg.other - leg.start for leg in legs]
                        same_offset |= len(set(offsets)) == 1
                        if first is None:
                            first = {"training_flank": side, "donor": donor,
                                     "components": (teacher, u, v, z),
                                     "legs": [(leg.start, leg.other, leg.width) for leg in legs],
                                     "offsets": offsets, "map": sorted(direct.items()),
                                     "forecasts": (fa, fb, fo)}
    return first, same_offset, (donor_possible, had_confirmations, had_conflict)


def cut_menu(tapes, cuts, groups_by_panel):
    evaluations = []
    for panel, (boundaries, groups) in enumerate(zip(cuts, groups_by_panel)):
        for cut in boundaries:
            flanks = [[i for i, g in enumerate(groups) if g.end <= cut],
                      [i for i, g in enumerate(groups) if g.start >= cut]]
            counts = list(map(len, flanks))
            donors = [sorted(set().union(*(groups[i].donors for i in flank))) for flank in flanks]
            repeated = [
                sorted(Counter(d for i in flank for d in groups[i].donors).items())
                for flank in flanks
            ]
            floor = min(counts) >= 3 and all(two_donors(f, groups) for f in flanks)
            witness, common_offset, stages = (None, False, (False, False, False))
            if floor:
                witness, common_offset, stages = best_witness(tapes, panel, groups, flanks)
            evaluations.append({"panel": panel, "cut": cut, "counts": counts, "donors": donors,
                                "donor_component_counts": repeated, "exposure": floor,
                                "witness": witness, "common_offset": common_offset, "stages": stages})
    return evaluations


def score(tapes, cuts, starts):
    rows, counts = discover(tapes, starts)
    groups = components(rows)
    evaluated = cut_menu(tapes, cuts, groups)
    return rows, counts, groups, evaluated


def brief(rows, groups, evaluated):
    return {"registrations": len(rows), "components": list(map(len, groups)),
            "registry_sha256": hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(),
            "floor": sum(e["exposure"] for e in evaluated),
            "calls": [[e["panel"], e["cut"]] for e in evaluated if e["witness"]],
            "any_component_both": sum(min(e["counts"]) >= 1 for e in evaluated),
            "max_smaller_flank": max(min(e["counts"]) for e in evaluated),
            "common_offsets": [[e["panel"], e["cut"]] for e in evaluated if e["common_offset"]]}


def choose(evaluated):
    candidates = [e for e in evaluated if e["witness"]]
    return min(candidates, key=lambda e: (-min(e["counts"]), -sum(e["counts"]), e["panel"], e["cut"]),
               default=None)


def free_runs(length, mask):
    """Return half-open runs of unprotected cells."""
    splits = [-1] + sorted(mask) + [length]
    return [(lo + 1, hi) for lo, hi in zip(splits, splits[1:]) if lo + 1 < hi]


class ProtectedEuler:
    def __init__(self, tape, mask):
        self.tape = tape
        self.mask = mask
        self.inventory = Counter(zip(tape, tape[1:]))
        self.blocks = []
        for start, end in free_runs(len(tape), mask):
            left, right = max(0, start - 1), min(len(tape), end + 1)
            self.blocks.append((start, end, left, EulerSampler(tape[left:right])))

    def draw(self, rng):
        result = self.tape[:]
        for start, end, left, sampler in self.blocks:
            run = sampler.draw(rng)
            result[start:end] = run[start - left:end - left]
        assert all(result[i] == self.tape[i] for i in self.mask)
        assert Counter(zip(result, result[1:])) == self.inventory
        assert result[0] == self.tape[0] and result[-1] == self.tape[-1]
        return result


def packing(starts, width):
    chosen = []
    end = -1
    for start in starts:
        if start >= end:
            chosen.append(start)
            end = start + width
    return chosen


def geometry(tapes, cuts, masks, menus):
    result = []
    for panel, (tape, boundaries, mask) in enumerate(zip(tapes, cuts, masks)):
        checks = []
        for cut in boundaries:
            entry = {}
            for width in WIDTHS:
                left = [i for i in menus[width][panel] if i + width <= cut]
                right = [i for i in menus[width][panel] if i >= cut]
                entry[width] = [packing(left, width), packing(right, width)]
            checks.append({"cut": cut, "pack": entry})
        result.append({"panel": NAMES[panel], "length": len(tape),
                       "free_runs": free_runs(len(tape), mask), "cuts": checks})
    return result


def serialize_groups(groups):
    return [[{"span": [c.start, c.end], "donors": sorted(c.donors),
              "legs": [[leg.donor, leg.start, leg.other, leg.width] for leg in c.legs]}
             for c in panel] for panel in groups]


def main():
    begin = time.perf_counter()
    tapes, cuts, masks = read_inputs()
    starts = starts_menu(list(map(len, tapes)), masks)
    receipt = geometry(tapes, cuts, masks, starts)
    rows, registrations, groups, evaluated = score(tapes, cuts, starts)
    eye = brief(rows, groups, evaluated)
    samplers = [ProtectedEuler(t, m) for t, m in zip(tapes, masks)]
    sample_rng = random.Random(353399)
    null_summaries, null_tapes, hamming = [], [], []
    distinct = [set() for _ in NAMES]
    for _ in range(399):
        draw = [sampler.draw(sample_rng) for sampler in samplers]
        new_rows, _, new_groups, new_cuts = score(draw, cuts, starts)
        null_summaries.append(brief(new_rows, new_groups, new_cuts))
        for seen, tape in zip(distinct, draw):
            seen.add(tuple(tape))
        hamming.append(sum(a != b for old, new in zip(tapes, draw) for a, b in zip(old, new)))
        null_tapes.append(draw)
    hamming_range = [min(hamming), median(hamming), max(hamming)]
    tail = (1 + sum(len(row["calls"]) >= len(eye["calls"]) for row in null_summaries)) / 400
    bulk = GENERATED / "eye_null_tapes.json"
    bulk_sha = write_json(bulk, null_tapes)
    write_json(RESULTS / "eye.json",
               {"eye": eye, "registration_counts": registrations, "registry": rows,
                "groups": serialize_groups(groups), "cuts": evaluated, "geometry": receipt,
                "null": null_summaries, "tail": tail, "hamming": hamming_range,
                "distinct_null_panels": list(map(len, distinct)),
                "distinct_null_packets": len({tuple(map(tuple, p)) for p in null_tapes}),
                "null_sha256": bulk_sha, "null_bytes": bulk.stat().st_size,
                "seconds": time.perf_counter() - begin})
    print(json.dumps({"eye": eye, "registration_counts": registrations, "tail": tail,
                      "null_hamming": hamming_range, "elapsed": time.perf_counter() - begin}))


if __name__ == "__main__":
    main()
