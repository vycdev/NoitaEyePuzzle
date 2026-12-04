"""Frozen W309 endpoint-role statistic and the two conditional nulls."""

import csv
import hashlib
import itertools
import json
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = ROOT / "data/derived/trigrams.csv"
OUT = ROOT / "results/work/W309"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
TRAIN = ("E1", "W1", "E2", "E3", "E4")
HOLD = ("W2", "W3", "W4", "E5")
DRAWS = 399


@dataclass(frozen=True)
class Row:
    panel: str
    number: int
    start: int
    cells: tuple


@dataclass(frozen=True)
class Endpoints:
    row: Row
    head: int
    tail: int

    def groups(self):
        return self.row.cells[self.head:self.head + 2], self.row.cells[self.tail:self.tail + 2]


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def read_csv():
    names = {("east" if p[0] == "E" else "west") + p[1]: p for p in PANELS}
    records = {p: [] for p in PANELS}
    with CSV.open(newline="") as stream:
        for record in csv.DictReader(stream):
            panel = names[record["message"]]
            index = int(record["index"])
            row = int(record["row_pair"])
            digits = tuple(map(int, record["digits_base5"]))
            value = int(record["value"])
            assert index == len(records[panel])
            assert len(digits) == 3 and all(0 <= digit < 5 for digit in digits)
            assert value == 25 * digits[0] + 5 * digits[1] + digits[2]
            records[panel].append((row, value))
    panels = {}
    for panel, raw in records.items():
        assert raw[0][0] == 0 and raw[1][1] == 66
        rows = []
        start = 0
        for row, group in itertools.groupby(raw[1:], key=lambda x: x[0]):
            cells = tuple(value for _, value in group)
            assert row == len(rows)
            rows.append(Row(panel, row, start, cells))
            start += len(cells)
        assert not has_double(value for row in rows for value in row.cells)
        panels[panel] = rows
    return panels


def read_cores():
    pattern = re.compile(
        r"^\| P(\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|",
        re.MULTILINE,
    )
    passages = pattern.findall(ATLAS.read_text())
    assert [int(record[0]) for record in passages] == list(range(1, 19))
    cores = {p: set() for p in PANELS}
    for _, first, start, end, second, start2, end2 in passages:
        assert int(end) - int(start) == int(end2) - int(start2)
        cores[first].update(range(int(start), int(end)))
        cores[second].update(range(int(start2), int(end2)))
    assert sum(map(len, cores.values())) == 363
    return cores


def masks_for(cores, opening=True, atlas=True):
    return {
        panel: (set(range(24)) if opening else set()) | (cores[panel] if atlas else set())
        for panel in PANELS
    }


def eligible(panels, masks, inward=(0, 0)):
    result = {}
    left, right = inward
    for panel, rows in panels.items():
        result[panel] = []
        for row in rows:
            head, tail = left, len(row.cells) - 2 - right
            if row.number == 0 and head == 0:
                continue
            if tail + 2 - head < 8:
                continue
            mask = masks[panel]
            span = range(row.start + head, row.start + tail + 2)
            end_cells = span[:2], span[-2:]
            if any(cell in mask for block in end_cells for cell in block):
                continue
            if sum(cell not in mask for cell in span) < 8:
                continue
            result[panel].append(Endpoints(row, head, tail))
    return result


def group_data(endpoints):
    return {p: tuple(point.groups() for point in endpoints[p]) for p in PANELS}


def training(groups, train=TRAIN):
    frequency = Counter()
    partners = defaultdict(set)
    earliest = {}
    for panel in train:
        for number, (initial, ending) in enumerate(groups[panel]):
            frequency[ending] += 1
            partners[ending].add(initial)
            earliest.setdefault(ending, (PANELS.index(panel), number))
    candidates = sorted(
        (ending for ending, initials in partners.items() if len(initials) >= 2),
        key=lambda ending: (-frequency[ending], earliest[ending]),
    )
    return candidates, frequency, partners


def exposure(groups, partners, selected, hold=HOLD):
    forward, reverse = set(), set()
    forward_rows = reverse_rows = 0
    selected = set(selected)
    for panel in hold:
        for initial, ending in groups[panel]:
            if ending in selected and initial not in partners[ending]:
                forward.add((ending, initial))
                forward_rows += 1
            if initial in selected and ending not in partners[initial]:
                reverse.add((initial, ending))
                reverse_rows += 1
    return {
        "F": len(forward), "R": len(reverse), "D": len(forward) - len(reverse),
        "T": len({ending for ending, _ in forward}),
        "forward_rows": forward_rows, "reverse_rows": reverse_rows,
        "forward": sorted(forward), "reverse": sorted(reverse),
    }


def observe(groups):
    candidates, frequency, partners = training(groups)
    selected = candidates[:4]
    return {
        **exposure(groups, partners, selected),
        "selected": [(ending, frequency[ending], sorted(partners[ending])) for ending in selected],
        "training_qualified": len(candidates),
    }


def geometry(groups, hold=HOLD):
    counts = {p: len(groups[p]) for p in hold}
    rows, panels = sum(counts.values()), sum(bool(count) for count in counts.values())
    return {"by_panel": counts, "rows": rows, "panels": panels, "passes": rows >= 12 and panels >= 3}


def has_double(values):
    previous = None
    for value in values:
        if value == previous:
            return True
        previous = value
    return False


def directions(rows, points):
    """Enumerate all legal joint swap masks for one panel."""
    original = tuple(point.groups() for point in points)
    candidates = []
    for mask in range(1 << len(points)):
        changes = {}
        swapped = []
        for bit, (point, pair) in enumerate(zip(points, original)):
            if (mask >> bit) & 1:
                initial, ending = pair
                cells = list(point.row.cells)
                cells[point.head:point.head + 2] = ending
                cells[point.tail:point.tail + 2] = initial
                changes[point.row.number] = cells
                swapped.append((ending, initial))
            else:
                swapped.append(pair)
        full = (value for row in rows for value in changes.get(row.number, row.cells))
        if not has_double(full):
            candidates.append((mask, tuple(swapped)))
    assert candidates and candidates[0] == (0, original)
    return candidates


def reassign_finals(rows, points):
    """Keep heads at their observed sites and exchange only whole final groups."""
    groups = tuple(point.groups() for point in points)
    initials = tuple(initial for initial, _ in groups)
    original_finals = tuple(ending for _, ending in groups)
    legal = []
    for finals in sorted(set(itertools.permutations(original_finals))):
        changes = {}
        for point, ending in zip(points, finals):
            cells = list(point.row.cells)
            cells[point.tail:point.tail + 2] = ending
            changes[point.row.number] = cells
        full = (value for row in rows for value in changes.get(row.number, row.cells))
        if not has_double(full):
            legal.append((finals, tuple(zip(initials, finals))))
    assert original_finals in {finals for finals, _ in legal}
    return legal


def evaluate(panels, endpoints, seed, fixed_margins=False):
    groups = group_data(endpoints)
    observed = observe(groups)
    floor = geometry(groups)
    if fixed_margins:
        choices = {
            p: reassign_finals(panels[p], endpoints[p]) if p in HOLD else [(0, groups[p])]
            for p in PANELS
        }
    else:
        choices = {p: directions(panels[p], endpoints[p]) for p in PANELS}
    rng = random.Random(seed)
    trace = []
    for _ in range(DRAWS):
        drawn = {p: rng.choice(choices[p]) for p in PANELS}
        null = observe({p: drawn[p][1] for p in PANELS})
        trace.append((tuple(drawn[p][0] for p in PANELS), null["D"], null["T"], null["training_qualified"]))
    tail = 1 + sum(score >= observed["D"] for _, score, _, _ in trace)
    return {
        "seed": seed,
        "geometry": floor,
        "observed": observed,
        "legal_per_panel": {p: len(choices[p]) for p in PANELS},
        "null_D": dict(sorted(Counter(score for _, score, _, _ in trace).items())),
        "null_T": dict(sorted(Counter(count for _, _, count, _ in trace).items())),
        "null_candidates": dict(sorted(Counter(count for _, _, _, count in trace).items())),
        "null_trace_sha256": digest(trace),
        "p_numerator": tail,
        "p_denominator": DRAWS + 1,
        "call": floor["passes"] and observed["T"] >= 3 and observed["D"] > 0 and tail <= 20,
    }


def opportunity(groups, train=TRAIN, hold=HOLD):
    candidates, frequency, partners = training(groups, train)
    forward = exposure(groups, partners, candidates, hold)
    return {
        "geometry": geometry(groups, hold),
        "training_qualified": len(candidates),
        "training_repeated": sum(count >= 2 for count in frequency.values()),
        "forward_ending_ceiling": forward["T"],
        "forward_witness_groups": forward["forward"],
    }


def footprint(panels, masks, endpoints):
    used = {panel: {point.row.number for point in points} for panel, points in endpoints.items()}
    table = {}
    for panel, rows in panels.items():
        table[panel] = []
        for row in rows:
            stop = row.start + len(row.cells)
            positions = set(range(row.start, stop))
            ends = list(range(row.start, row.start + 2)) + list(range(stop - 2, stop))
            table[panel].append({
                "row": row.number,
                "body": (row.start, stop),
                "masked": len(positions & masks[panel]),
                "masked_ends": sorted(set(ends) & masks[panel]) if len(row.cells) >= 4 else None,
                "eligible": row.number in used[panel],
            })
    return table


def self_check():
    row = Row("W2", 1, 12, (1, 2, 8, 9, 6, 8, 4, 5))
    point = Endpoints(row, 0, 6)
    safe = Row("W2", 2, 20, (9, 0, 7, 3, 5, 2, 6, 0))
    unsafe = Row("W2", 2, 20, (2, 0, 7, 3, 5, 2, 6, 0))
    assert len(directions([row, safe], [point])) == 2
    assert len(directions([row, unsafe], [point])) == 1
    interior_conflict = Row("W2", 1, 12, (1, 2, 5, 9, 6, 8, 4, 5))
    assert len(directions([interior_conflict], [Endpoints(interior_conflict, 0, 6)])) == 1

    groups = {panel: () for panel in PANELS}
    a, b, c, d, e = (1, 2), (7, 8), (9, 10), (4, 5), (11, 12)
    groups["E1"] = ((a, d), (a, d), (b, d), (d, a))
    groups["E2"] = ((c, a),)
    groups["W2"] = ((e, d), (e, d), (b, d), (d, e))
    result = observe(groups)
    assert [ending for ending, _, _ in result["selected"]] == [d, a]
    assert (result["F"], result["R"], result["D"], result["T"]) == (1, 1, 0, 1)
    assert (result["forward_rows"], result["reverse_rows"]) == (2, 1)


if __name__ == "__main__":
    self_check()
    print("W309 primary statistic and seam checks passed")
