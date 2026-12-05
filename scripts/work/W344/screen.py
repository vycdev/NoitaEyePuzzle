"""Registered copy-affiliation screen. Run from the repository root with Python -B."""

import argparse
import csv
import hashlib
import json
import random
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W344"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FULL_NAMES = tuple(("east" if p[0] == "E" else "west") + p[1] for p in NAMES)
EAST = dict(zip(NAMES, (1, -1) * 4 + (1,)))
ATLAS_NOTE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
ATLAS_JSON = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
PREFIX = 24


@dataclass(frozen=True)
class Passage:
    name: str
    left: str
    start: int
    right: str
    other: int
    length: int


@dataclass(frozen=True)
class Leg:
    row: str
    start: int
    end: int
    donor: str
    cells: tuple


@dataclass(frozen=True)
class Component:
    start: int
    end: int
    rows: tuple
    donors: tuple

    @property
    def strength(self):
        return sum(len(cells) for _, cells in self.donors)


def read_atlas():
    pattern = re.compile(
        r"^\| (P\d\d) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) "
        r"\| (-?\d+) \| (\d+) \|",
        re.M,
    )
    passages = []
    for row, left, a, end_a, right, b, end_b, step, width in pattern.findall(ATLAS_NOTE.read_text()):
        a, end_a, b, end_b, step, width = map(int, (a, end_a, b, end_b, step, width))
        assert end_a - a == end_b - b == width and b - a == step
        passages.append(Passage(row, left, a, right, b, width))
    assert [row.name for row in passages] == [f"P{i:02}" for i in range(1, 19)]
    return passages


def read_csv():
    lookup = dict(zip(FULL_NAMES, NAMES))
    values = {name: [] for name in NAMES}
    pairs = {name: [] for name in NAMES}
    with CSV.open(newline="") as stream:
        for item in csv.DictReader(stream):
            name = lookup[item["message"]]
            assert len(values[name]) == int(item["index"])
            values[name].append(int(item["value"]))
            pairs[name].append(int(item["row_pair"]))
    assert all(values[p][1] == 66 and pairs[p][0] == pairs[p][1] == 0 for p in NAMES)
    cuts = {p: [i - 1 for i in range(1, len(pairs[p])) if pairs[p][i] != pairs[p][i - 1]]
            for p in NAMES}
    return {p: values[p][1:] for p in NAMES}, cuts


def repeat_cells(values, passage):
    a, b = passage.start, passage.other
    assert a + passage.length <= len(values[passage.left])
    assert b + passage.length <= len(values[passage.right])
    start = max(0, PREFIX - a, PREFIX - b)
    positions = defaultdict(list)
    forward, reverse = {}, {}
    for k in range(start, passage.length):
        x, y = values[passage.left][a + k], values[passage.right][b + k]
        if forward.setdefault(x, y) != y or reverse.setdefault(y, x) != x:
            raise ValueError(f"{passage.name} has an invalid registered relabelling")
        positions[x, y].append(k)
    supported = {pair: offsets for pair, offsets in positions.items() if len(offsets) >= 2}
    return start, supported


def build_components(values, passages):
    legs = defaultdict(list)
    arrows = {}
    for passage in passages:
        clip, supported = repeat_cells(values, passage)
        arrows[passage.name] = [[x, y, ks] for (x, y), ks in sorted(supported.items())]
        if not supported:
            continue
        a, b, width = passage.start, passage.other, passage.length
        cells = tuple(sorted((a + k, b + k) for ks in supported.values() for k in ks))
        legs[passage.left].append(Leg(passage.name, a + clip, a + width, passage.right, cells))
        legs[passage.right].append(Leg(passage.name, b + clip, b + width, passage.left,
                                       tuple((y, x) for x, y in cells)))
    output = {}
    for panel in NAMES:
        groups = []
        right_edge = -1
        for leg in sorted(legs[panel], key=lambda leg: (leg.start, leg.end, leg.row)):
            if leg.start >= right_edge:
                groups.append([])
            groups[-1].append(leg)
            right_edge = max(right_edge, leg.end)
        components = []
        for group in groups:
            donor_cells = defaultdict(set)
            for leg in group:
                donor_cells[leg.donor].update(leg.cells)
            components.append(Component(
                min(leg.start for leg in group),
                max(leg.end for leg in group),
                tuple(sorted(leg.row for leg in group)),
                tuple((name, tuple(sorted(cells))) for name, cells in sorted(donor_cells.items())),
            ))
        output[panel] = components
    return output, arrows


def strongest(components):
    return min(
        range(len(components)),
        key=lambda i: (-components[i].strength, components[i].start,
                       components[i].end, components[i].rows),
        default=None,
    )


def component_signs(components, labels):
    signs = []
    for component in components:
        panel_signs = {labels[name] for name, _ in component.donors}
        signs.append(next(iter(panel_signs)) if len(panel_signs) == 1 else 0)
    return signs


def cut_stats(components, signs, cut, omit=None):
    counts = [[0, 0], [0, 0]]
    donors = [[set(), set()], [set(), set()]]
    for idx, (component, sign) in enumerate(zip(components, signs)):
        if idx == omit or sign == 0:
            continue
        if component.end <= cut:
            flank = 0
        elif component.start >= cut:
            flank = 1
        else:
            continue
        direction = int(sign == 1)
        counts[flank][direction] += 1
        donors[flank][direction].update(name for name, _ in component.donors)
    orientations = []
    means = []
    adequate = []
    for (west, east), affiliations in zip(counts, donors):
        sign = (east > west) - (east < west)
        orientations.append(sign)
        means.append(Fraction(east - west, east + west) if east + west else Fraction())
        direction = int(sign == 1)
        adequate.append(sign != 0 and (west, east)[direction] >= 2
                        and len(affiliations[direction]) >= 2)
    score = means[1] - means[0] if all(adequate) and orientations[0] == -orientations[1] else Fraction()
    return score, tuple(orientations), {
        "counts_W_E": counts,
        "donors_W_E": [[sorted(group) for group in flank] for flank in donors],
        "means": [str(mean) for mean in means],
        "score": str(score),
    }


def run_panel(components, cuts, labels, detailed=False):
    holdout = strongest(components)
    signs = component_signs(components, labels)
    fits = [cut_stats(components, signs, cut, holdout) for cut in cuts]
    best = max(range(len(cuts)), key=lambda idx: abs(fits[idx][0]), default=None)
    info = {"withheld": holdout, "why": "no_training_cut", "training_cut": None}
    if detailed:
        info["signs"] = signs
        info["training"] = [(cut, fit[2]) for cut, fit in zip(cuts, fits)]
        info["full_menu"] = [(cut, cut_stats(components, signs, cut)[2]) for cut in cuts]
    if best is None or fits[best][0] == 0:
        return Fraction(), None, info
    cut = cuts[best]
    train_score, directions, _ = fits[best]
    held = components[holdout]
    location = 0 if held.end <= cut else 1 if held.start >= cut else None
    info.update(training_cut=cut, training_direction=1 if train_score > 0 else -1,
                withheld_flank=location)
    reruns = [cut_stats(components, signs, cut, omission)
              for omission in (None, *range(len(components)))]
    if detailed:
        info["reruns"] = [run[2] for run in reruns]
    if location is None or signs[holdout] != directions[location]:
        info["why"] = "forecast_missed"
        return Fraction(), None, info
    if any(score * train_score <= 0 for score, _, _ in reruns):
        info["why"] = "full_or_deletion_rule"
        return Fraction(), None, info
    info["why"] = "pass"
    return min(abs(score) for score, _, _ in reruns), cut, info


def run_menu(components, cuts, ranking=None, detailed=False):
    candidates = {}
    detail = {}
    for panel in NAMES:
        labels = EAST
        if ranking is not None:
            donors = [donor for donor in ranking if donor != panel]
            east_count = 4 if EAST[panel] == 1 else 5
            labels = {p: (1 if i < east_count else -1) for i, p in enumerate(donors)}
        score, cut, trace = run_panel(components[panel], cuts[panel], labels, detailed)
        candidates[panel] = (score, cut)
        if detailed:
            detail[panel] = trace
    selected = max(NAMES, key=lambda p: candidates[p][0])
    score, cut = candidates[selected]
    return score, selected if score else None, cut, detail


def exposure(components, cuts):
    output = {}
    for panel in NAMES:
        group = components[panel]
        geometry = []
        for cut in cuts[panel]:
            before = [c for c in group if c.end <= cut]
            after = [c for c in group if c.start >= cut]
            flank_donors = [{name for c in flank for name, _ in c.donors}
                            for flank in (before, after)]
            geometry.append({
                "cut": cut, "components": [len(before), len(after)],
                "donors": [sorted(names) for names in flank_donors],
                "straddling": len(group) - len(before) - len(after),
            })
        output[panel] = geometry
    return output


def pack_components(components):
    return {panel: [
        {"span": [c.start, c.end], "rows": c.rows, "donors": dict(c.donors), "strength": c.strength}
        for c in group] for panel, group in components.items()}


def write_result(name, result, start):
    result["seconds"] = round(time.perf_counter() - start, 6)
    path = RESULTS / (name + ".json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"{path.relative_to(ROOT)} {result['seconds']:.3f}s")


def eye():
    start = time.perf_counter()
    values, cuts = read_csv()
    passages = read_atlas()
    components, arrows = build_components(values, passages)
    score, panel, cut, detail = run_menu(components, cuts, detailed=True)
    rng = random.Random(344399)
    null = []
    for _ in range(399):
        ranking = rng.sample(NAMES, len(NAMES))
        perm_score, perm_panel, perm_cut, _ = run_menu(components, cuts, ranking)
        null.append([ranking, str(perm_score), perm_panel, perm_cut])
    inclusive_hits = sum(Fraction(row[1]) >= score for row in null)
    print("eye selection", panel, cut, score, "inclusive", inclusive_hits + 1, "/ 400")
    write_result("eye", {
        "inputs": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in (CSV, ATLAS_NOTE)},
        "cuts": cuts, "arrows": arrows, "components": pack_components(components),
        "exposure": exposure(components, cuts), "detail": detail, "eye": [str(score), panel, cut],
        "conditional_null": null, "tail_count_inclusive": inclusive_hits + 1,
    }, start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("eye", "calibration"))
    args = parser.parse_args()
    if args.arm == "eye":
        eye()
    else:
        from plants import calibration

        calibration()


if __name__ == "__main__":
    main()
