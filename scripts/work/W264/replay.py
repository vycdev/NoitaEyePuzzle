"""Independent W264 replay from literal pupil records and the triangle CSV."""

import csv
import json
from collections import Counter, defaultdict
from itertools import combinations, groupby
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W264"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def load_literal():
    raw = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    positions = {name: {(cell["row"], cell["x2"]): cell["orientation"]
                        for cell in raw[name]["glyphs"]} for name in NAMES}
    trigrams = defaultdict(list)
    occurrence = Counter()
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for line in csv.DictReader(handle):
            name, orient = line["message"], line["type"]
            band = int(line["row_pair"])
            key = name, band, orient
            edge = 6 * occurrence[key]
            occurrence[key] += 1
            row = 2 * band
            if orient == "up":
                sites = ((row, edge), (row, edge + 2), (row + 1, edge + 1))
            else:
                assert orient == "down"
                sites = ((row + 1, edge + 5), (row + 1, edge + 3), (row, edge + 4))
            digits = tuple(positions[name][site] for site in sites)
            assert "".join(map(str, digits)) == line["digits_base5"]
            assert int(line["digits_base5"], 5) == int(line["value"])
            trigrams[name].append((int(line["index"]), sites, digits))
    for name in NAMES:
        assert [index for index, _, _ in trigrams[name]] == list(range(len(trigrams[name])))
        assert Counter(site for _, sites, _ in trigrams[name] for site in sites) == Counter(positions[name].keys())
    return positions, trigrams


def union_components(points):
    parent = {site: site for site in points}

    def root(site):
        while parent[site] != site:
            site = parent[site]
        return site

    for (r, x), (s, y) in combinations(sorted(points), 2):
        if (s - r, abs(y - x)) in {(0, 2), (1, 1)}:
            parent[root((s, y))] = root((r, x))
    groups = defaultdict(list)
    for site in sorted(points):
        groups[root(site)].append(site)
    return sorted(groups.values())


def scan_lines(points, fixed_axis):
    axis = 1 - fixed_axis
    result = []
    for _, line in groupby(sorted(points, key=lambda p: (p[fixed_axis], p[axis])),
                           key=lambda p: p[fixed_axis]):
        for _, run in groupby(enumerate(line), key=lambda item: item[1][axis] - 2 * item[0]):
            segment = [site for _, site in run]
            if len(segment) > 1:
                result.append((segment[0], len(segment)))
    return sorted(result)


def lookup_visits(trigrams):
    stream = [digits[0] for _, _, digits in trigrams[1:]]
    edges = [i for i in range(1, len(stream)) if stream[i - 1] != stream[i]]
    return [(lo, hi - lo, stream[lo]) for lo, hi in zip(edges, edges[1:])]


def serialize(content):
    return json.loads(json.dumps(content))


def visit_witness(name, start, length, trigrams):
    # Include the boundaries which make the run fully bounded.
    return {"panel": name, "body_start": start, "length": length,
            "boundary_and_run": trigrams[start:start + length + 2]}


def replay_controls(stored):
    for example in stored["region_pairs"]:
        points = {(r, 2 * c + r % 2): int(ch) for r, line in enumerate(example["lines"])
                  for c, ch in enumerate(line) if ch != "."}
        clue = [points[site] for site in ((0, 0), (0, 2), (1, 1))]
        predicted = {digit + 1 if example["map"] == "forward" else 5 - digit for digit in clue}
        row, col = example["gap"]
        for is_gap, expected in ((False, example["plant_sizes"]), (True, example["gap_sizes"])):
            current = points.keys() - ({(row, 2 * col + row % 2)} if is_gap else set())
            main, = [g for g in union_components(current)
                     if len(g) >= 6 and len({site[0] for site in g}) >= 2]
            actual = {length for _, length in scan_lines(main, 0) + scan_lines(main, 1)}
            assert actual == set(expected)
            assert (actual == predicted) != is_gap
    for example in stored["visit_pairs"]:
        planted = example["runs"]
        index, changed = example["changed_run"], example["replacement"]
        for is_mutant in (False, True):
            row = [direction for i, (direction, length) in enumerate(planted)
                   for _ in range(changed if is_mutant and i == index else length)]
            framed = [None] + [(None, None, (direction,)) for direction in row]
            runs = lookup_visits(framed)
            assert [direction for _, _, direction in runs] == [d for d, _ in planted[1:-1]]
            assert [length for _, length, _ in runs] == [
                changed if is_mutant and i == index else length for i, (_, length) in enumerate(planted[1:-1], 1)]
            bad = sum(a[1] == b[1] for a, b in zip(runs, runs[1:]))
            assert bad == (example["mutant_adjacency_failures"] if is_mutant else 0)


def replay():
    started = perf_counter()
    positions, trigrams = load_literal()
    reported = json.loads((OUT / "screen.json").read_text())
    replay_controls(reported["controls"])
    walks = {name: lookup_visits(trigrams[name]) for name in NAMES}
    evidence = [(direction, (name, start, length)) for name in NAMES[:6]
                for start, length, direction in walks[name]]
    anchors = dict(reversed(evidence))
    assert {str(digit): [NAMES.index(name), start, length] for digit, (name, start, length)
            in anchors.items()} == reported["visit_anchors"]
    witnesses = {"region": {}, "visit": {}}
    component_count = span_count = run_count = adjacency_count = 0
    for idx, (name, primary) in enumerate(zip(NAMES, reported["panels"])):
        assert primary["name"] == name
        split = "calibration" if idx < 6 else "transfer"
        sorted_components = union_components(positions[name])
        assert len(sorted_components) == len(primary["geometry"])
        component_count += len(sorted_components)
        checks = {item["component"]: item for item in primary["region"]}
        for actual, expected in zip(sorted_components, primary["geometry"]):
            assert serialize(actual) == expected["pupils"]
            eligible = len(actual) >= 6 and len({r for r, _ in actual}) >= 2
            assert eligible == expected["eligible"]
            if not eligible:
                continue
            horizontal, vertical = scan_lines(actual, 0), scan_lines(actual, 1)
            assert serialize(horizontal) == expected["horizontal"]
            assert serialize(vertical) == expected["vertical"]
            span_count += len(horizontal) + len(vertical)
            ordered_spans = [(site, length, (0, 2)) for site, length in horizontal]
            ordered_spans += [(site, length, (2, 0)) for site, length in vertical]
            lengths = {length for _, length, _ in ordered_spans}
            assert sorted(lengths) == expected["sizes"]
            site_set = set(actual)
            clue = next((tri for tri in trigrams[name] if site_set.issuperset(tri[1])), None)
            assert serialize(clue[:2] if clue else None) == expected["clue"]
            check = checks[expected["component"]]
            digits = clue[2] if clue else None
            assert serialize(digits) == check["digits"]
            for label, direction_chart in (("forward", "12345"), ("reverse", "54321")):
                named = {int(direction_chart[d]) for d in digits} if digits else None
                assert (sorted(named) if named is not None else None) == check["named"][label]
                matches = named == lengths
                assert matches == check["matches"][label]
                key = f"{split}_{label}"
                if matches or key in witnesses["region"]:
                    continue
                example = next(((site, length, step) for site, length, step in ordered_spans
                                if length not in (named or set())), None)
                cells = []
                if example:
                    (r, x), length, (dr, dx) = example
                    cells = [(r + j * dr, x + j * dx, positions[name][(r + j * dr, x + j * dx)])
                             for j in range(length)]
                witnesses["region"][key] = {"panel": name, "clue": clue, "named": sorted(named or []),
                                            "span_set": sorted(lengths), "unlisted_span": cells}
        runs = walks[name]
        expected = primary["visit"]
        assert serialize(runs) == expected["runs"]
        run_count += len(runs)
        for index, (start, length, d) in enumerate(runs):
            anchor = anchors.get(d)
            matches = anchor is not None and length == anchor[2]
            assert matches == expected["matches"][index]
            key = f"{split}_fixed_length"
            if not matches and key not in witnesses["visit"]:
                witnesses["visit"][key] = {"direction": d,
                                           "run": visit_witness(name, start, length, trigrams[name]),
                                           "calibration_run": visit_witness(*anchor, trigrams[anchor[0]])
                                           if anchor is not None else None}
        for index, ((start, length, _), (next_start, next_length, _)) in enumerate(zip(runs, runs[1:])):
            adjacency_count += 1
            unequal = length != next_length
            assert unequal == expected["adjacency"][index]
            key = f"{split}_neighbor"
            if not unequal and key not in witnesses["visit"]:
                witnesses["visit"][key] = [visit_witness(name, start, length, trigrams[name]),
                                           visit_witness(name, next_start, next_length, trigrams[name])]
    output = {"components": component_count, "spans": span_count, "bounded_runs": run_count,
              "adjacent_pairs": adjacency_count, "replayed_toy_pairs": 16, "witnesses": witnesses,
              "seconds": perf_counter() - started}
    (OUT / "replay.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "witnesses"}))


if __name__ == "__main__":
    replay()
