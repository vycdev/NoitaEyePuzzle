"""Independently replay the W019 graph and certificate against messages.json."""

import hashlib
import json
from bisect import bisect_right
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "data/derived/messages.json"
RESULTS = ROOT / "results/work/W019"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
CUTOFF = 24
TARGET = 31
LABELS = tuple(range(83))


def load_json(raw):
    messages = json.loads(raw)["messages"]
    bodies = []
    for engine_id, name in enumerate(NAMES):
        message = messages[name]
        assert message["engine_id"] == engine_id
        values = []
        for index, trigram in enumerate(message["trigrams"]):
            a, b, c = trigram["digits"]
            value = 25 * a + 5 * b + c
            assert trigram["index"] == index and trigram["value"] == value
            values.append(value)
        assert message["values"] == values and values[1] == 66
        bodies.append(values[1:])
    return bodies


def violates(first, second):
    """Find a gap between consecutive positions of first with no second inside."""
    for left, right in zip(first, first[1:]):
        next_second = bisect_right(second, left)
        if next_second == len(second) or second[next_second] > right:
            return True
    return False


def reference_edges(bodies):
    position_tables = []
    for body in bodies:
        positions = {label: [] for label in LABELS}
        for index in range(CUTOFF, len(body)):
            positions[body[index]].append(index)
        position_tables.append(positions)

    edges = set()
    for a, b in combinations(LABELS, 2):
        for positions in position_tables:
            first, second = positions[a], positions[b]
            if first and second and (violates(first, second) or violates(second, first)):
                edges.add((a, b))
                break
    return edges


def replay_witnesses(bodies, eye):
    clique = eye["certificate"]
    primary = eye["primary_certificate"]
    assert sorted(set(clique)) == clique
    assert set(clique) <= set(LABELS)
    assert primary == (clique[:TARGET] if len(clique) >= TARGET else None)
    primary_pairs = set(combinations(primary, 2)) if primary else set()
    checked = set()
    for witness in eye["certificate_witnesses"]:
        pair = tuple(witness["pair"])
        assert pair not in checked
        checked.add(pair)
        repeated = witness["repeated"]
        assert repeated in pair
        partner, = set(pair) - {repeated}
        body_index = witness["body"]
        assert 0 <= body_index < len(bodies)
        body = bodies[body_index]
        left, right, other = (witness[key] for key in ("left", "right", "other"))
        assert CUTOFF <= left < right < len(body)
        assert CUTOFF <= other < len(body)
        assert body[left] == body[right] == repeated and body[other] == partner
        assert all(label not in pair for label in body[left + 1:right])
    assert checked == set(combinations(clique, 2))
    assert primary_pairs <= checked
    return len(checked), len(primary_pairs)


def main():
    start = perf_counter()
    eye_raw = (RESULTS / "eye.json").read_bytes()
    eye = json.loads(eye_raw)
    assert tuple(eye["body_names"]) == NAMES
    assert eye["cutoff"] == CUTOFF and tuple(eye["labels"]) == LABELS

    raw = INPUT.read_bytes()
    bodies = load_json(raw)
    assert list(map(len, bodies)) == eye["body_lengths"]
    assert [len(body) - CUTOFF for body in bodies] == eye["suffix_lengths"]
    assert [hashlib.sha256(bytes(body)).hexdigest() for body in bodies] == eye["body_sha256"]

    edges = reference_edges(bodies)
    assert eye["pairs"] == len(list(combinations(LABELS, 2)))
    assert edges == {tuple(pair) for pair in eye["edge_pairs"]}
    assert len(edges) == eye["incompatible_edges"] == len(eye["edge_pairs"])
    checked, primary_checked = replay_witnesses(bodies, eye)

    coloring = eye["coloring_if_no_target_clique"]
    if coloring is not None:
        assert set(map(int, coloring)) == set(LABELS)
        assert all(coloring[str(a)] != coloring[str(b)] for a, b in edges)

    receipt = {
        "status": "pass",
        "input": str(INPUT.relative_to(ROOT)),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "screen_receipt_sha256": hashlib.sha256(eye_raw).hexdigest(),
        "body_cells_compared": sum(map(len, bodies)),
        "pairs_compared": eye["pairs"],
        "primary_witnesses_verified": primary_checked,
        "all_clique_witnesses_verified": checked,
        "coloring_verified": coloring is not None,
        "wall_seconds": perf_counter() - start,
    }
    with (RESULTS / "verification.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")
    print(f"Verified {eye['pairs']} pair classifications and {checked} clique edges, including {primary_checked} primary edges")


if __name__ == "__main__":
    main()
