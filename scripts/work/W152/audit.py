"""Re-read physical positions and independently audit persisted W152 witnesses."""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W152"
GENERATED = ROOT / "generated/work_W152"
WINDOWS = (
    (8, "east4", 71, "west4", 74, 26),
    (10, "east4", 60, "east5", 61, 25),
    (14, "west4", 71, "east5", 69, 25),
    (17, "west4", 37, "east5", 36, 25),
)
FIELD = range(83)


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open("rb") as source:
        digest = hashlib.sha256()
        for data in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(data)
    return digest.hexdigest()


def physical_values(rendered):
    all_digits = Counter()
    cells = []
    rows = rendered["rows"]
    for row in range(0, len(rows), 2):
        top, bottom = rows[row:row + 2]
        for col in range(0, max(len(top), len(bottom)), 3):
            up = ((row, col), (row, col + 1), (row + 1, col))
            down = ((row + 1, col + 2), (row + 1, col + 1), (row, col + 2))
            for triangle in (up, down):
                existing = [(r, c) for r, c in triangle if c < len(rows[r])]
                if not existing:
                    continue
                assert len(existing) == 3
                digits = "".join(str(rows[r][c]) for r, c in existing)
                cells.append(int(digits, 5))
                all_digits.update(existing)
    assert all_digits == Counter((r, c) for r, line in enumerate(rows) for c in range(len(line)))
    assert cells == rendered["values"]
    return cells


def sources():
    path = ROOT / "data/derived/messages.json"
    messages = read(path)["messages"]
    physical = {name: physical_values(rendered) for name, rendered in messages.items()}
    path = ROOT / "data/derived/trigrams.csv"
    indexed = {}
    with path.open(newline="") as source:
        for record in csv.DictReader(source):
            name, position = record["message"], int(record["index"])
            value = int(record["digits_base5"], 5)
            assert value == int(record["value"])
            assert (name, position) not in indexed
            indexed[name, position] = value
    assert indexed == {(name, index): j for name, sequence in physical.items()
                       for index, j in enumerate(sequence)}
    alphabet = {x for seq in physical.values() for x in seq[1:]}
    windows = {}
    for i, left, start, right, dest, length in WINDOWS:
        pairs = [(physical[left][start + 1 + j], physical[right][dest + 1 + j]) for j in range(length)]
        assert pairs == [(indexed[left, start + 1 + j], indexed[right, dest + 1 + j]) for j in range(length)]
        windows[i] = pairs
    assert len(alphabet) == len(FIELD)
    return alphabet, windows, len(indexed)


def witness_replay(alphabet, windows, pair, witness, anchors=()):
    chart = {int(glyph): coord for glyph, coord in witness["chart"].items()}
    assert chart.keys() == alphabet and set(chart.values()) == set(FIELD)
    assert all(chart[glyph] == coord for coord, glyph in enumerate(anchors))
    n = 0
    for i, a, b in zip(pair, witness["slopes"], witness["intercepts"]):
        assert 0 < a < 83 and 0 <= b < 83
        for source, target in windows[i]:
            assert (a * chart[source] + b) % 83 == chart[target]
            n += 1
    return n


def audit_census(alphabet, windows):
    declared = read(RESULTS / "census.json")
    path = ROOT / declared["bulk"]["path"]
    assert path == GENERATED / "w_series.jsonl"
    assert path.stat().st_size == declared["bulk"]["size"] and sha(path) == declared["bulk"]["sha256"]
    seen = set()
    occurrences = 0
    with path.open() as source:
        for line in source:
            row = json.loads(line)
            pair = tuple(row["pair"])
            a, b = row["slopes"]
            i = (a - 1) * 82 + b - 1
            assert i == row["full_menu_cell_index"]
            key = pair, i
            assert key not in seen
            seen.add(key)
            assert declared["pairs"][f"{pair[0]}.{pair[1]}"]["combined"][i] == "S"
            assert witness_replay(alphabet, windows, pair, row) == row["rows_replayed"]
            occurrences += row["rows_replayed"]
    expected = {(tuple(map(int, key.split("."))), i)
                for key, entry in declared["pairs"].items()
                for i, cell in enumerate(entry["combined"]) if cell == "S"}
    assert seen == expected
    exclusions = 0
    for entry in declared["pairs"].values():
        assert len(entry["primary"]) == len(entry["cover"]) == len(entry["combined"]) == 82**2
        for primary, cover, verdict in zip(entry["primary"], entry["cover"], entry["combined"]):
            if verdict == "S":
                assert primary == "S"
            elif verdict == "X":
                assert primary in "ICX" and cover in "ICX"
                exclusions += 1
            else:
                raise AssertionError(f"unclosed slope cell with trace {primary}{cover}{verdict}")
    return len(seen), occurrences, exclusions


def audit_anchor_spaces(name, suffix=""):
    path = RESULTS / (name + ".json")
    if not path.exists():
        return {}
    input_summary = read(path)
    counts = Counter()
    for key, profile in input_summary["anchors"].items():
        bulk = profile["bulk"]
        assert bulk["file"] == f"intercept_space_{key}{suffix}.json"
        path = GENERATED / bulk["file"]
        assert path.stat().st_size == bulk["size"] and sha(path) == bulk["sha256"]
        detail = read(path)
        assert len(detail) == profile["retained_linear_profiles"]
        assert len({item["slope_index"] for item in detail}) == len(detail)
        assert len(detail) == profile["summary"].get("linear_feasible", 0)
        counts["anchor_pairs"] += 1
        counts["linear_surviving_profiles"] += len(detail)
        counts["linear_rejected"] += profile["summary"].get("linear_rejected", 0)
        counts["unrun"] += profile["summary"].get("unrun", 0)
    return dict(counts)


def replay_shared(alphabet, windows, witness, anchors):
    slopes = {int(k): v for k, v in witness["slopes"].items()}
    shifts = {int(k): v for k, v in witness["shifts"].items()}
    assert slopes[10] == slopes[14] * slopes[8] % 83
    assert shifts[10] == (slopes[14] * shifts[8] + shifts[14]) % 83
    counts = Counter()
    for key, chart in witness["charts"].items():
        pair = tuple(map(int, key.split(".")))
        assert chart["slopes"] == [slopes[i] for i in pair]
        assert chart["intercepts"] == [shifts[i] for i in pair]
        counts["charts"] += 1
        counts["physical_rows"] += witness_replay(alphabet, windows, pair, chart, anchors)
    assert counts["charts"] == 6
    return counts


def audit_shared(alphabet, windows):
    counts = Counter()
    input_names = ("free_anchors", "unrestricted_anchors")
    for name in input_names:
        path = RESULTS / (name + ".json")
        if not path.exists():
            continue
        scores = read(path)["settings"]
        for entry in scores.values():
            if entry["status"] != "compatible":
                continue
            counts.update(replay_shared(alphabet, windows, entry["witness"], entry["anchors"]))
    for name in ("anchor_space", "two_anchor_agl"):
        path = RESULTS / (name + ".json")
        if not path.exists():
            continue
        for key, entry in read(path)["anchors"].items():
            if entry["first_witness"]:
                anchors = tuple(map(int, key.split(".")))
                counts.update(replay_shared(alphabet, windows, entry["first_witness"], anchors))
    return dict(counts)


def main():
    alphabet, windows, corpus_count = sources()
    charts, occurrences, exclusions = audit_census(alphabet, windows)
    preserved = read(RESULTS / "provenance.json")["prior"]["historical_sha256"]
    for name, prior_hash in preserved.items():
        assert sha(ROOT / "results/work/W131" / name) == prior_hash
    record = {"corpus_triangles_equal": corpus_count,
              "aligned_rows_equal": sum(map(len, windows.values())), "slope_witnesses": charts,
              "dual_route_slope_exclusions": exclusions, "slope_witness_rows_replayed": occurrences,
              "preserved_W131_paths": len(preserved), "anchor_spaces_QR": audit_anchor_spaces("anchor_space"),
              "anchor_space_additional_AGL": audit_anchor_spaces("two_anchor_agl", ".AGL"),
              "shared_action_witnesses": audit_shared(alphabet, windows)}
    (RESULTS / "final_audit.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(record)


if __name__ == "__main__":
    main()
