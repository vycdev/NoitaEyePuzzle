"""Verify repeat-sign placement without assigning any plaintext names."""

import json
import random
from itertools import combinations, permutations
from pathlib import Path
from time import perf_counter, process_time

import replay
from trial import (
    MAX_DRAWS, MENU, NAMES, NULL_COUNT, RESERVED, ROOT, RANKS, arm_max, evaluate, eye_bodies,
    no_double, sha256,
)

OUTPUT = ROOT / "results/work/W238/structure.json"
SHUFFLE_SEED = 20261204239
OPENING = 24


def predecessor_witnesses(bodies, ranks):
    starts = {rank: [] for rank in ranks}
    followers = {rank: {} for rank in ranks}
    for panel, wire in enumerate(bodies):
        starts[wire[0]].append(panel)
        for index, (previous, rank) in enumerate(zip(wire, wire[1:]), 1):
            followers[rank].setdefault(previous, (panel, index))
    return starts, followers


def legal_run_reset(wire, reserved):
    if wire[0] in reserved:
        return False
    for marker, previous in zip(reserved[1:], reserved):
        if any(rank == marker and left != previous for left, rank in zip(wire, wire[1:])):
            return False
    return no_double([rank for rank in wire if rank not in reserved])


def single_marker_witness(bodies, marker):
    for panel, wire in enumerate(bodies):
        if wire[0] == marker:
            return panel, 0
        for index, (left, current, right) in enumerate(zip(wire, wire[1:], wire[2:]), 2):
            if current == marker and left == right:
                return panel, index
    return None


def projection_failure(bodies, pair):
    for panel, wire in enumerate(bodies):
        projected = [(index, rank) for index, rank in enumerate(wire) if rank in pair]
        for (first, left), (second, right) in zip(projected, projected[1:]):
            if left == right:
                return panel, first, second
    return None


def streaming_failure(bodies, pair):
    for panel, wire in enumerate(bodies):
        last, last_index = None, None
        for index, rank in enumerate(wire):
            if rank in pair:
                if last == rank:
                    return panel, last_index, index
                last, last_index = rank, index
    return None


def simulate(wire, reserved, carry=False):
    last = None
    phase = 0
    for index, rank in enumerate(wire):
        if rank in reserved:
            if last is None or rank != reserved[phase]:
                return index
            phase = (phase + 1) % len(reserved)
        else:
            if rank == last:
                return index
            last = rank
            if not carry:
                phase = 0
    return None


def phase_wire(text, letters, reserved, carry):
    output = []
    previous = None
    emitted = 0
    for letter in text:
        if previous == letter:
            output.append(reserved[emitted % len(reserved)])
            emitted += 1
        else:
            output.append(letters[letter])
            if not carry:
                emitted = 0
            previous = letter
    return output


def tiny_controls():
    ranks = tuple(range(4))
    pairs = list(permutations(ranks, 2))
    cases = [(marker,) for marker in ranks] + pairs
    tiny_count = 0
    wires = [()]
    for _ in range(7):
        wires = [(*prefix, rank) for prefix in wires for rank in ranks
                 if not prefix or prefix[-1] != rank]
        for wire in wires:
            for reserved in cases:
                legal = replay.expand(wire, "ABCD", "", reserved)[1] is None
                assert legal_run_reset(wire, reserved) == legal
                assert (simulate(wire, reserved) is None) == legal
                if len(reserved) == 1:
                    assert (single_marker_witness([wire], reserved[0]) is None) == legal
                tiny_count += 1
    positive = 0
    for named in permutations(ranks):
        for size in (2, 3):
            reserved = named[-size:]
            texts = ("AAABBBAAAAABBBBAAB", "BBBAABAAAAABBBA") if size == 2 else ("AAAAAA", "AAAAA")
            letters = dict(zip("AB", named[:-size]))
            for carry in (False, True):
                bodies = [phase_wire(text, letters, reserved, carry) for text in texts]
                assert all(no_double(wire) for wire in bodies)
                assert all(simulate(wire, reserved, carry) is None for wire in bodies)
                if carry:
                    assert all(projection_failure(bodies, pair) is None
                               for pair in combinations(reserved, 2))
                else:
                    assert all(legal_run_reset(wire, reserved) for wire in bodies)
                    starts, predecessors = predecessor_witnesses(bodies, ranks)
                    for marker, previous in zip(reserved[1:], reserved):
                        assert not starts[marker]
                        assert set(predecessors[marker]) == {previous}
                positive += 1
    return tiny_count, positive


def opening_fixed(wire, rng):
    interior = wire[OPENING:-1]
    for draw in range(1, MAX_DRAWS + 1):
        rng.shuffle(interior)
        candidate = [*wire[:OPENING], *interior, wire[-1]]
        if no_double(candidate):
            assert sorted(candidate) == sorted(wire)
            return candidate, draw
    raise RuntimeError(f"opening-fixed shuffle exceeded {MAX_DRAWS} draws")


def physical_witness(physical, panel, index):
    return {"body": NAMES[panel], "body_index": index, "raw_index": index + 1,
            **physical[panel][index + 1]}


def main():
    start, cpu = perf_counter(), process_time()
    tiny_count, positive = tiny_controls()
    glyph_chart, bodies, physical = eye_bodies()
    ranks = sorted(RANKS)
    starts, predecessors = predecessor_witnesses(bodies, ranks)
    assert len(glyph_chart) == 83
    eligible_next = [rank for rank in ranks if not starts[rank] and len(predecessors[rank]) == 1]
    single_witnesses = [single_marker_witness(bodies, marker) for marker in ranks]
    single_legal = [rank for rank, witness in enumerate(single_witnesses) if witness is None]
    for marker in ranks:
        assert (marker in single_legal) == all(simulate(wire, (marker,)) is None for wire in bodies)

    run_survivors, pred_survivors = [], []
    for pair in permutations(ranks, 2):
        left, right = pair
        if right in eligible_next and left in predecessors[right]:
            pred_survivors.append(pair)
        parsed = all(legal_run_reset(wire, pair) for wire in bodies)
        assert parsed == all(simulate(wire, pair) is None for wire in bodies)
        if parsed:
            run_survivors.append(pair)

    carry_survivors, carry_witnesses = [], []
    for pair in combinations(ranks, 2):
        witness = projection_failure(bodies, pair)
        assert witness == streaming_failure(bodies, pair)
        carry_witnesses.append(witness)
        if witness is None:
            carry_survivors.append(pair)
    literal_pair = tuple(RESERVED[-1])
    run_first = []
    for panel, wire in enumerate(bodies):
        failed = simulate(wire, literal_pair)
        if failed is not None:
            run_first.append(physical_witness(physical, panel, failed))
    projected_failure = projection_failure(bodies, literal_pair)
    fixed_projection = None
    if projected_failure:
        panel, first, second = projected_failure
        fixed_projection = [physical_witness(physical, panel, index) for index in (first, second)]

    rng = random.Random(SHUFFLE_SEED)
    eye = evaluate(bodies)
    controls = []
    for _ in range(NULL_COUNT):
        shuffled, attempts = zip(*(opening_fixed(wire, rng) for wire in bodies))
        rows = evaluate(shuffled)
        assert len(rows) == len(MENU)
        controls.append({
            "attempts": attempts,
            "scores": [row["score"] for row in rows],
            "arm_maxima": [arm_max(rows, reserved) for reserved in RESERVED],
        })
    comparisons = []
    for index, reserved in enumerate(RESERVED):
        target = arm_max(eye, reserved)
        scores = [control["arm_maxima"][index] for control in controls]
        inclusive = sum(score >= target for score in scores)
        comparisons.append({
            "eye": target, "null_at_least_eye": inclusive,
            "raw_upper": (inclusive + 1) / (NULL_COUNT + 1),
            "bonferroni_two_arms": min(1.0, 2 * (inclusive + 1) / (NULL_COUNT + 1)),
        })
    receipt = {
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "tiny_grammar_checks": tiny_count, "synthetic_phase_packets": positive,
        "start_panels_by_rank": starts, "predecessor_witnesses_by_rank": predecessors,
        "eligible_nonfirst": eligible_next, "run_pair_survivors": run_survivors,
        "predecessor_pair_survivors": pred_survivors, "fixed_run_first_rejections": run_first,
        "carry_pair_survivors": carry_survivors, "fixed_projected_pair_failure": fixed_projection,
        "carry_projection_witnesses_in_lexicographic_pair_order": carry_witnesses,
        "single_legal": single_legal, "single_rejection_witnesses_by_rank": single_witnesses,
        "opening_null_seed": SHUFFLE_SEED, "opening_length": OPENING,
        "opening_controls": controls, "opening_comparisons": comparisons,
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    OUTPUT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print({key: receipt[key] for key in ("run_pair_survivors", "carry_pair_survivors",
                                        "single_legal", "opening_comparisons", "wall_seconds")})


if __name__ == "__main__":
    main()
