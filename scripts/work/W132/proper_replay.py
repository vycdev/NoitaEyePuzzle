"""Independently replay every proper-graph placement surviving its 14 squares."""

from collections import Counter
from itertools import product, zip_longest
import json
from pathlib import Path
import subprocess

from proper_audit import planted_packet
from screen import (GENERATED, RESULTS, digest_path, edge_placement, eye_maps, native, packet,
                    usage, utc, verify_witness, write_json)
from run import closure, replay_collision


def paths(label):
    return GENERATED / f"{label}.jsonl", GENERATED / f"{label}_leaves.jsonl"


def run(label, maps, catalog, seconds, anchor=None):
    coverage, leaves = paths(label)
    args = [str(GENERATED / "proper_replay"), str(GENERATED / f"{catalog}.catalog"),
            str(coverage), str(leaves)]
    before = usage()
    output = subprocess.run(args, input=packet(83, 4, maps, seconds, anchor),
                            capture_output=True, check=True, text=True, timeout=seconds * 2 + 30)
    answer = json.loads(output.stdout)
    answer["measured_cpu_s"] = usage() - before
    for name, path in (("coverage", coverage), ("leaves", leaves)):
        answer[name + "_sha256"] = digest_path(path)
        answer[name + "_bytes"] = path.stat().st_size
    return answer


def compare(label, baseline, *, partial=False):
    count = 0
    coverage, _ = paths(label)
    with coverage.open() as actual, (GENERATED / f"{baseline}.jsonl").open() as expected:
        pairs = zip(actual, expected) if partial else zip_longest(actual, expected)
        for a, b in pairs:
            row_a, row_b = json.loads(a), json.loads(b)
            assert row_a["anchor"] == row_b["anchor"] and row_a["support"] == row_b["support"]
            count += 1
    return count


def walks(label, maps, available):
    samples, lengths, collision_free = [], Counter(), 0
    _, leaves = paths(label)
    with leaves.open() as log:
        for i, line in enumerate(log):
            if usage() >= available:
                return {"capped": True, "walked": i}
            assignment = json.loads(line)
            pairs = edge_placement(4, len(maps), assignment["anchor"], assignment["columns"])
            active_maps, active_pairs = zip(*[(m, p) for m, p in zip(maps, pairs) if p != (-1, -1)])
            assert len(active_maps) == 15
            _, path = closure(83, 9, active_maps, active_pairs)
            if path:
                replay_collision(active_maps, active_pairs, path)
                lengths[len(path)] += 1
                if len(samples) < 3:
                    samples.append({"assignment": assignment, "path": path})
            else:
                collision_free += 1
                check = native("separator", f"{label}_palette_{i}", 83, 4, maps, 5,
                               assignment["anchor"], assignment["columns"], proper=True)
                if check["status"] in {"SAT", "UNKNOWN"}:
                    return {"capped": False, "collision_free": collision_free, "walked": i + 1,
                            "palette": check, "samples": samples}
    return {"capped": False, "collision_free": collision_free,
            "walked": collision_free + sum(lengths.values()), "collision_lengths": lengths,
            "samples": samples}


def replay_saved_lower_bound(maps, hashes):
    source = Path("results/work/W106/proper16_eye.json")
    saved = json.loads(source.read_text())
    assert all(value == hashes[key] for key, value in saved["inputs"].items())
    case = next(row for row in saved["cases"] if row["result"]["status"] == "SAT")
    edges = set(map(tuple, case["transposed_edges"]))
    undeleted = set(product(range(5), range(5, 9)))
    restored = []
    for edge in sorted(undeleted - edges):
        missing = undeleted - edges - {edge}
        if len({a for a, _ in missing}) != 4 or len({b for _, b in missing}) != 4:
            continue
        full = (set(range(5)) - {a for a, _ in missing}).pop()
        assert edge[0] == full
        restored.append(edge)
    assert restored
    receipt = verify_witness(83, 5, 4, edges, maps, case["result"]["witness"])
    return {"source": str(source), "replay": receipt, "restored_full_column_slot_options": restored}


def main():
    start = usage()
    baseline = json.loads((RESULTS / "proper.json").read_text())
    allowable = 178 - baseline["measured_cpu_s"]
    plant, anchor, _ = planted_packet()
    control = run("proper_projection_control", plant, "proper_control", 10, anchor)
    assert control["status"] == "EXHAUSTED" and compare("proper_projection_control", "proper_control") == 1
    target = baseline["control"]
    with paths("proper_projection_control")[1].open() as leaves:
        assert any(row["anchor"] == target["anchor"] and row["columns"] == target["columns"]
                   for row in map(json.loads, leaves))
    maps, inputs = eye_maps()
    base = json.loads((RESULTS / "eye.json").read_text())
    assert base["inputs"] == inputs
    time_cap = min(95, allowable - (usage() - start) - 25)
    assert time_cap > 0
    eye = run("proper_projection_eye", maps, "eye_primary", time_cap)
    checked = compare("proper_projection_eye", "proper_eye", partial=eye["status"] != "EXHAUSTED")
    assert checked == eye["orbits"]
    walked = walks("proper_projection_eye", maps, start + allowable)
    walked["path_map_indexes"] = "zero-based index among retained map IDs in ascending order"
    lower = replay_saved_lower_bound(maps, inputs["inputs_sha256"])
    measured = usage() - start
    assert baseline["measured_cpu_s"] + measured < 180
    write_json("proper_replay", {"finished_utc": utc(), "measured_cpu_s": measured, "control": control,
                                  "eye": eye, "coverage_checked": checked, "reason_at_leaves": walked,
                                  "W106_proper_lower_bound": lower})
    print(json.dumps({"eye": eye, "walks": walked, "measured_cpu_s": measured}))


if __name__ == "__main__":
    main()
