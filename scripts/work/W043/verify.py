"""Rebuild W043's graph from physical eye rows and replay its certificates."""

import hashlib
import json
import sys
from bisect import bisect_right
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

INPUT = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W043"
CUTOFF = 24
TARGET = 31
LABELS = tuple(range(83))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def physical_bodies(raw):
    messages = json.loads(raw)["messages"]
    bodies, physical = [], []
    for engine_id, name in enumerate(NAMES):
        message = messages[name]
        assert message["engine_id"] == engine_id
        # Reconstruct the triangle coordinates and read their digits from the rows.
        rebuilt = triangles(message["rows"])
        values = [trigram["value"] for trigram in rebuilt]
        assert rebuilt == message["trigrams"]
        assert values == message["values"] and values[1] == 66
        bodies.append(values[1:])
        physical.append(rebuilt[1:])
    return bodies, physical


def faulty_intervals(repeated_positions, partner_positions, label):
    for left, right in zip(repeated_positions, repeated_positions[1:]):
        index = bisect_right(partner_positions, left)
        if index == len(partner_positions) or partner_positions[index] > right:
            yield left, right, label


def reference_witnesses(bodies):
    tables = []
    for body in bodies:
        positions = {label: [] for label in LABELS}
        for offset in range(CUTOFF, len(body)):
            positions[body[offset]].append(offset)
        tables.append(positions)

    witnesses = {}
    for a, b in combinations(LABELS, 2):
        for body_index, positions in enumerate(tables):
            first, second = positions[a], positions[b]
            if not first or not second:
                continue
            gaps = sorted([
                *faulty_intervals(first, second, a),
                *faulty_intervals(second, first, b),
            ])
            if len(gaps) >= 2:
                witnesses[(a, b)] = {
                    "body": body_index,
                    "gaps": [list(gap) for gap in gaps[:2]],
                    "firsts": [first[0], second[0]],
                }
                break
    return witnesses


def replay_clique(eye, bodies, witnesses):
    clique = eye["clique"]
    assert sorted(set(clique)) == clique and set(clique) <= set(LABELS)
    primary = clique[:TARGET] if len(clique) >= TARGET else []
    primary_edges = set(combinations(primary, 2))
    primary_by_body = dict.fromkeys(NAMES, 0)
    checked = set()
    for saved in eye["clique_witnesses"]:
        pair = tuple(saved["pair"])
        assert pair not in checked
        expected = witnesses[pair]
        assert saved == {"pair": list(pair), **expected}
        body_index = saved["body"]
        body = bodies[body_index]
        for label, offset in zip(pair, saved["firsts"]):
            assert CUTOFF <= offset < len(body) and body[offset] == label
        previous_right = CUTOFF
        for left, right, repeated in saved["gaps"]:
            assert previous_right <= left < right < len(body)
            assert repeated in pair and body[left] == body[right] == repeated
            assert all(label not in pair for label in body[left + 1:right])
            previous_right = right
        checked.add(pair)
        if pair in primary_edges:
            primary_by_body[NAMES[body_index]] += 1
    assert checked == set(combinations(clique, 2))
    assert primary_edges <= checked
    return primary, primary_by_body, len(checked)


def physical_example(physical, pair, witness):
    body_index = witness["body"]
    offsets = set(witness["firsts"])
    for left, right, _ in witness["gaps"]:
        offsets.update((left, right))
    return {
        "pair": pair,
        "body": NAMES[body_index],
        "witness": witness,
        "triangles": [
            {"body_offset": i, **physical[body_index][i]}
            for i in sorted(offsets)
        ],
    }


def main():
    start = perf_counter()
    eye_raw = (OUTPUT / "eye.json").read_bytes()
    eye = json.loads(eye_raw)
    raw = INPUT.read_bytes()
    bodies, physical = physical_bodies(raw)
    assert eye["body_names"] == NAMES
    assert eye["cutoff"] == CUTOFF and tuple(eye["labels"]) == LABELS
    assert list(map(len, bodies)) == eye["body_lengths"]
    assert [len(body) - CUTOFF for body in bodies] == eye["suffix_lengths"]
    assert [sha256(bytes(body)) for body in bodies] == eye["body_sha256"]

    witnesses = reference_witnesses(bodies)
    assert eye["pairs"] == len(list(combinations(LABELS, 2)))
    assert len(eye["edge_pairs"]) == len(witnesses)
    assert {tuple(pair) for pair in eye["edge_pairs"]} == witnesses.keys()
    primary, primary_by_body, checked = replay_clique(eye, bodies, witnesses)

    coloring = eye["coloring"]
    if coloring is not None:
        assert set(map(int, coloring)) == set(LABELS)
        assert len(set(coloring.values())) <= 30
        assert all(coloring[str(a)] != coloring[str(b)] for a, b in witnesses)
    clique = eye["clique"]
    example = None
    if len(clique) >= 2:
        pair = tuple(clique[:2])
        example = physical_example(physical, pair, witnesses[pair])
    receipt = {
        "status": "pass",
        "input": str(INPUT.relative_to(ROOT)),
        "input_sha256": sha256(raw),
        "eye_receipt_sha256": sha256(eye_raw),
        "physical_triangles_rebuilt": sum(map(len, bodies)) + len(bodies),
        "body_cells_compared": sum(map(len, bodies)),
        "pairs_compared": eye["pairs"],
        "incompatible_edges": len(witnesses),
        "clique_edges_verified": checked,
        "primary_clique": primary,
        "primary_edges_verified_by_body": primary_by_body,
        "coloring_verified": coloring is not None,
        "physical_example": example,
        "wall_seconds": perf_counter() - start,
    }
    with (OUTPUT / "verification.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")
    print(f"Verified {eye['pairs']} pair classifications and {checked} clique edges from physical rows")


if __name__ == "__main__":
    main()
