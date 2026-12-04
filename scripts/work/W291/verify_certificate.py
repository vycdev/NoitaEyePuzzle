"""Verify the frozen W291 support result without the solver or generated files."""

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
RESULT = ROOT / "results/work/W291"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def load(relative):
    return json.loads((ROOT / relative).read_bytes())


def changed_positions(left, right):
    assert len(left) == len(right)
    return [i for i, (a, b) in enumerate(zip(left, right)) if a != b]


def main():
    start = perf_counter()
    freeze = load("results/work/W265/freeze.json")
    decision = load(RESULT / "decision.json")
    preflight = load(RESULT / "preflight.json")
    assert decision["completed"] and decision["status"] == "no_legal_route"
    replay_path = "scripts/work/W265/replay.py"
    files = preflight["eye_sources"] + [
        next(entry for entry in freeze["files"] if entry["path"] == replay_path)
    ]
    for entry in files:
        contents = (ROOT / entry["path"]).read_bytes()
        assert len(contents) == entry["bytes"] and hashlib.sha256(contents).hexdigest() == entry["sha256"]
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / replay_path.rsplit("/", 1)[0])]
    from corpus import triangles
    from replay import LETTERS, emit

    messages = load("data/derived/messages.json")["messages"]
    triangles_by_body = {name: triangles(messages[name]["rows"]) for name in NAMES}
    physical = {name: [cell["value"] for cell in row] for name, row in triangles_by_body.items()}
    indexed = {name: [] for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            indexed[record["message"]].append((int(record["index"]), int(record["value"])))
    raw = {}
    for name in NAMES:
        numbers = sorted(indexed[name])
        assert [i for i, _ in numbers] == list(range(len(numbers)))
        raw[name] = [value for _, value in numbers]
    assert raw == physical
    assert [len(raw[name]) - 1 for name in NAMES] == freeze["lengths"]
    assert {name: values[0] for name, values in raw.items()} == preflight["frame_values"]
    sorted_chart = sorted({value for values in raw.values() for value in values[1:]})
    assert len(sorted_chart) == freeze["modulus"] and sorted_chart == preflight["ascending_chart"]
    assert LETTERS == freeze["alphabet"]

    # Map the complete constant-body emission images back to raw glyphs.
    # For any rail order, the input cell at a given output slot can use each letter.
    unequal_orders = ((2, 0, 4, 1, 3), (4, 0, 2, 3, 1))
    per_body = {}
    for name in NAMES:
        body = physical[name][1:]
        constant_outputs = [emit(letter * len(body), unequal_orders) for letter in LETTERS]
        supports = [{sorted_chart[rank] for rank in column} for column in zip(*constant_outputs)]
        assert all(len(support) == len(LETTERS) for support in supports)
        outside = [i for i, (value, support) in enumerate(zip(body, supports)) if value not in support]
        original = decision["violations_by_body"][name]
        assert len(outside) == original["violations"]
        tail_start = len(body) - len(body) % 10
        assert sum(i >= tail_start for i in outside) == original["tail_violations"]
        assert outside[0] == original["first_violation"]["body_index"]
        assert triangles_by_body[name][outside[0] + 1] == original["first_violation"]["triangle"]
        per_body[name] = {
            "body_length": len(body), "outside_support": len(outside),
            "outside_support_hex_mask_lsb_first": hex(sum(1 << i for i in outside)),
            "at_or_after_24": sum(i >= 24 for i in outside),
            "before_wrap": sum(i < 83 for i in outside),
            "at_or_after_wrap": sum(i >= 83 for i in outside),
        }
    assert sum(body["outside_support"] for body in per_body.values()) == decision["independent_violations"]

    panel = "east1"
    rows = [row[:] for row in messages[panel]["rows"]]
    rows[1][2] = (rows[1][2] + 1) % 5
    altered_physical = [cell["value"] for cell in triangles(rows)]
    physical_mismatches = changed_positions(altered_physical, raw[panel])
    assert physical_mismatches == [1]
    swapped_frame = raw[panel][:]
    swapped_frame[0], swapped_frame[1] = swapped_frame[1], swapped_frame[0]
    csv_mismatches = changed_positions(physical[panel], swapped_frame)
    assert csv_mismatches == [0, 1]

    receipt = {
        "utc": subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
        "wall_seconds": perf_counter() - start, "literal_emissions": len(LETTERS) * len(NAMES),
        "raw_triangles_agreed": sum(map(len, raw.values())), "bodies": per_body,
        "controls": {"one_eye_corruption_raw_indices": physical_mismatches,
                     "frame_swap_raw_indices": csv_mismatches},
    }
    with (RESULT / "literal_certificate.json").open("x", encoding="utf-8") as file:
        json.dump(receipt, file, indent=2, sort_keys=True)
        file.write("\n")
    print(json.dumps({key: sum(body[key] for body in per_body.values())
                      for key in ("outside_support", "at_or_after_24", "before_wrap", "at_or_after_wrap")}))


if __name__ == "__main__":
    main()
