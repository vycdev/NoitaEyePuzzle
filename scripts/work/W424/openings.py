"""Register S3 opening coordinates and verify them from both public carriers."""
from collections import Counter
import csv
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W424"
NOTE = ROOT / "notes/work/WORK_W424.md"
CONTRACT = ROOT / "results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json"
JSON_CARRIER = ROOT / "data/derived/messages.json"
CSV_CARRIER = ROOT / "data/derived/trigrams.csv"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles


def dump(name, data):
    (RESULTS / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def read_contract():
    opening = json.loads(CONTRACT.read_text(encoding="utf-8"))["opening"]
    edges = [tuple(tuple(site) for site in pair) for pair in opening]
    assert len(edges) == len(set(edges)) == 109
    return edges


def prefixes_from_edges(edges, lengths):
    """Use a separate graph at each clock. Components name the shared prefixes."""
    parents_at_clock = []
    for clock in range(max(lengths)):
        panel_ids = [i for i, size in enumerate(lengths) if clock < size]
        components = {i: {i} for i in panel_ids}
        for (i, t), (j, u) in edges:
            assert t == u
            if t == clock:
                assert components[i] is not components[j]
                union = components[i] | components[j]
                for panel in union:
                    components[panel] = union
        parents_at_clock.append({panel: min(group) for panel, group in components.items()})
    return parents_at_clock


def pair_depths(groups, n):
    depths = {}
    for i, j in combinations(range(n), 2):
        matches = [group.get(i) is not None and group.get(i) == group.get(j)
                   for group in groups]
        depth = matches.index(False) if False in matches else len(matches)
        assert not any(matches[depth:]), (i, j, depth)
        depths[i, j] = depth
    return depths


def register():
    assert "Fixed at 2026-12-05T13:05:25Z" in NOTE.read_text(encoding="utf-8")
    aligned = read_contract()
    groups = prefixes_from_edges(aligned, LENGTHS)
    depths = pair_depths(groups, len(LENGTHS))
    shifted = [((a, t), (b, t + 1)) for (a, t), (b, _) in aligned
               if t + 1 < depths[a, b]]
    matched = sorted(aligned)[:len(shifted)]
    assert 0 < len(shifted) < len(aligned)
    dump("registration.json", {
        "panel_order": NAMES, "body_lengths": LENGTHS,
        "clock_zero": "physical trigram 1",
        "aligned": aligned, "shifted_right_plus_one": shifted,
        "matched_aligned": matched,
        "pair_depths": [[a, b, d] for (a, b), d in depths.items()],
    })
    print(f"Registered {len(aligned)} aligned and {len(shifted)} shifted coordinates.")


def from_json():
    data = json.loads(JSON_CARRIER.read_text(encoding="utf-8"))["messages"]
    rebuilt = {name: triangles(data[name]["rows"]) for name in NAMES}
    for name in NAMES:
        assert rebuilt[name] == data[name]["trigrams"]
        assert [row["value"] for row in rebuilt[name]] == data[name]["values"]
    return rebuilt


def verify_csv(rebuilt):
    columns = ["message", "index", "row_pair", "type", "digits_base5", "value"]
    packets = {name: [] for name in NAMES}
    with CSV_CARRIER.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == columns
        for row in reader:
            name = row["message"]
            index = len(packets[name])
            assert int(row["index"]) == index
            digits = row["digits_base5"]
            assert len(digits) == 3 and all(digit in "01234" for digit in digits)
            value = int(digits, 5)
            parsed = rebuilt[name][index]
            assert value == int(row["value"]) == parsed["value"]
            assert list(map(int, digits)) == parsed["digits"]
            assert int(row["row_pair"]) == parsed["row_pair"]
            assert row["type"] == parsed["type"]
            packets[name].append(value)
    assert all(len(packets[name]) == len(rebuilt[name]) for name in NAMES)
    return [packets[name] for name in NAMES]


def observed_edges(panels):
    """Independent literal-prefix grouping. No model parameters are evaluated."""
    aligned = []
    widths = Counter()
    for clock in range(max(map(len, panels))):
        first_by_prefix = {}
        for panel, glyphs in enumerate(panels):
            if clock >= len(glyphs):
                continue
            prefix = tuple(glyphs[:clock + 1])
            first_panel = first_by_prefix.setdefault(prefix, panel)
            if first_panel != panel:
                aligned.append(((first_panel, clock), (panel, clock)))
                widths[clock] += 1
    return aligned, widths


def verify_eyes():
    start = perf_counter()
    registration = json.loads((RESULTS / "registration.json").read_text(encoding="utf-8"))
    registered = [tuple(map(tuple, edge)) for edge in registration["aligned"]]
    raw = verify_csv(from_json())
    bodies = [glyphs[1:] for glyphs in raw]
    assert tuple(map(len, bodies)) == LENGTHS
    observed, widths = observed_edges(bodies)
    assert set(observed) == set(registered)
    observed_depths = []
    for a, b, _ in registration["pair_depths"]:
        first_difference = next((t for t, (left, right) in enumerate(zip(bodies[a], bodies[b]))
                                 if left != right), min(len(bodies[a]), len(bodies[b])))
        observed_depths.append([a, b, first_difference])
    assert observed_depths == registration["pair_depths"]
    comparisons = 0
    for (a, t), (b, u) in registered:
        assert t == u
        for clock in range(t + 1):
            # For each common parameter assignment, equal state expressions and
            # equal next glyph extend both paths through the same transition.
            assert bodies[a][clock] == bodies[b][clock]
            comparisons += 1
    independent_shifted = [((a, t), (b, u + 1)) for (a, t), (b, u) in registered
                           if bodies[a][:t + 2] == bodies[b][:u + 2]]
    assert independent_shifted == [tuple(map(tuple, edge))
                                   for edge in registration["shifted_right_plus_one"]]
    output = {
        "raw_carrier_cells_verified": sum(map(len, raw)),
        "body_cells": sum(map(len, bodies)),
        "literal_trie_rank": len(observed),
        "formal_cancellations": len(registered),
        "registered_prefix_cells_rechecked_with_multiplicity": comparisons,
        "edges_by_zero_based_body_depth": dict(sorted(widths.items())),
        "pair_depth_histogram": dict(sorted(Counter(row[2] for row in observed_depths).items())),
        "shifted_right_plus_one_count": len(independent_shifted),
        "distinct_eye_bases_or_reader_banks_evaluated": 0,
        "wall_seconds": perf_counter() - start,
    }
    dump("structural.json", output)
    print(json.dumps(output))


if __name__ == "__main__":
    {"register": register, "verify-eyes": verify_eyes}[sys.argv[1]]()
