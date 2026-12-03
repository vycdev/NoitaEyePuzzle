"""Independently replay W002 using the literal raw-to-output transition."""

import hashlib
from itertools import product
import json
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "data/derived/messages.json"
RESULTS = ROOT / "results/work/W002"
NAMES = ("east1", "west1", "east2")
MODULUS = 83
RANKS = (0, *range(33, 59))
SURVIVOR = 255


def sign(clock):
    return (-1) ** (clock % 2)


def raw_choices(previous, emitted, modulus):
    return [raw for raw in range(modulus)
            if (raw + (raw == previous)) % modulus == emitted]


def raw_prefix_sums(body, start, modulus):
    """The free initial offset absorbs the first correction."""
    sums = {sign(start) * body[0] % modulus}
    prefixes = [sums]
    for i, (previous, emitted) in enumerate(zip(body, body[1:]), start=1):
        signed = [sign(start + i) * raw for raw in raw_choices(previous, emitted, modulus)]
        sums = {(total + raw) % modulus for total in sums for raw in signed}
        assert sums, (previous, emitted)
        prefixes.append(sums)
    return prefixes


def common_centers(prefixes, starts, inverse, ranks, modulus):
    first = max(starts)
    stop = min(start + len(tape) for start, tape in zip(starts, prefixes))
    return [tuple({(inverse * total - sign(clock) * rank) % modulus
                   for total in tape[clock - start] for rank in ranks}
                  for start, tape in zip(starts, prefixes))
            for clock in range(first, stop)]


def direct_tiny_failures(bodies, starts, inverse, ranks, modulus):
    """Enumerate all raw prefixes, then intersect ordinary sets per offset pair."""
    tapes = []
    for body, start in zip(bodies, starts):
        choices = [[sign(start) * body[0]]]
        for i, (previous, emitted) in enumerate(zip(body, body[1:]), start=1):
            choices.append([sign(start + i) * raw
                            for raw in raw_choices(previous, emitted, modulus)])
        tapes.append([{(inverse * sum(path) - sign(start + i) * rank) % modulus
                       for path in product(*choices[:i + 1]) for rank in ranks}
                      for i in range(len(body))])
    first = max(starts)
    stop = min(start + len(tape) for start, tape in zip(starts, tapes))
    aligned = [tape[first - start:stop - start] for tape, start in zip(tapes, starts)]
    rows = list(zip(*aligned))
    failures = bytearray()
    for west, east in product(range(modulus), repeat=2):
        index = next((i for i, (a, b, c) in enumerate(rows)
                      if not (a & {(value - west) % modulus for value in b}
                              & {(value - east) % modulus for value in c})), SURVIVOR)
        failures.append(index)
    return bytes(failures)


def offset_failures(rows, modulus):
    """Propagate offset domains by enumerating the possible common centers.

    A bit represents an E2 offset, not a center. For a fixed E1 witness x,
    the allowed E2 offsets are c-x for c in E2's set. For each W1 offset,
    union those domains across all x whose x+offset is in W1's set.
    """
    full = (1 << modulus) - 1
    active = {west: full for west in range(modulus)}
    failures = bytearray([SURVIVOR]) * modulus**2
    for index, (first, second, third) in enumerate(rows):
        assert index < SURVIVOR
        third_mask = sum(1 << center for center in third)
        doubled = third_mask | (third_mask << modulus)
        east_by_witness = [(center, (doubled >> center) & full) for center in first]
        still_active = {}
        for west, east_domain in active.items():
            allowed = 0
            for witness, east_offsets in east_by_witness:
                if (witness + west) % modulus in second:
                    allowed |= east_offsets & east_domain
                    if allowed == east_domain:
                        break
            if allowed:
                still_active[west] = allowed
            removed = east_domain ^ allowed
            while removed:
                bit = removed & -removed
                failures[west * modulus + bit.bit_length() - 1] = index
                removed ^= bit
        active = still_active
        if not active:
            break
    return bytes(failures)


def replay():
    start = perf_counter()
    receipt = json.loads((RESULTS / "eye.json").read_bytes())
    source = INPUT.read_bytes()
    source_hash = hashlib.sha256(source).hexdigest()
    assert receipt["input_sha256"] == source_hash
    assert receipt["ranks"] == list(RANKS)
    messages = json.loads(source)["messages"]
    tapes = [messages[name]["values"] for name in NAMES]
    bodies = [tape[1:] for tape in tapes]
    markers = tuple(tape[0] for tape in tapes)
    marker_starts = tuple(marker % 4 for marker in markers)
    assert receipt["markers"] == list(markers)
    assert receipt["body_lengths"] == [len(body) for body in bodies]
    assert receipt["marker_starts"] == list(marker_starts)

    proof = (RESULTS / "marker-first-rejections.bin").read_bytes()
    assert len(proof) == (MODULUS - 1) * MODULUS**2
    assert hashlib.sha256(proof).hexdigest() == receipt["marker_proof_sha256"]
    assert len(receipt["representative_grids"]) == 37
    settings_checked = survivors = marker_settings_checked = marker_survivors = 0
    covered = set()
    prefix_tables = [{d: raw_prefix_sums(body, d, MODULUS) for d in range(4)} for body in bodies]

    for grid in receipt["representative_grids"]:
        starts = tuple(grid["starts"])
        marker_grid = starts == marker_starts
        relatives = {tuple(d + delta for d in starts)
                     for delta in range(-min(starts), 4 - max(starts))}
        assert relatives == {tuple(lift) for lift in grid["covered_starts"]}
        assert not covered.intersection(relatives)
        covered.update(relatives)
        first = max(starts)
        stop = min(d + len(body) for d, body in zip(starts, bodies))
        assert grid["common_clock_range"] == [first, stop - 1]
        prefixes = [table[d] for table, d in zip(prefix_tables, starts)]

        assert len(grid["per_scale"]) == MODULUS - 1
        grid_survivors = 0
        for inverse, trial in enumerate(grid["per_scale"], start=1):
            rows = common_centers(prefixes, starts, inverse, RANKS, MODULUS)
            failures = offset_failures(rows, MODULUS)
            trial_survivors = failures.count(SURVIVOR)
            max_rejection = max((i for i in failures if i != SURVIVOR), default=-1)
            assert trial == [hashlib.sha256(failures).hexdigest(), trial_survivors,
                             max_rejection + 1], (starts, inverse)
            grid_survivors += trial_survivors
            settings_checked += len(failures)
            if marker_grid:
                begin = (inverse - 1) * MODULUS**2
                assert failures == proof[begin:begin + MODULUS**2], inverse
                marker_settings_checked += len(failures)
        assert grid["survivors"] == grid_survivors
        survivors += grid_survivors
        if marker_grid:
            marker_survivors = grid_survivors

    assert covered == set(product(range(4), repeat=3))
    assert marker_settings_checked == len(proof)
    assert settings_checked == 37 * len(proof) == receipt["enumerated_settings"]
    assert survivors == receipt["enumerated_survivors"]
    assert marker_survivors == receipt["marker_survivors"]
    verified = {
        "input_sha256": source_hash,
        "replayer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "eye_receipt_sha256": hashlib.sha256((RESULTS / "eye.json").read_bytes()).hexdigest(),
        "marker_proof_sha256": hashlib.sha256(proof).hexdigest(),
        "marker_first_rejections_byte_matched": marker_settings_checked,
        "replayed_representative_grids": len(receipt["representative_grids"]),
        "replayed_settings": settings_checked,
        "replayed_rejections": settings_checked - survivors,
        "replayed_survivors": survivors,
        "covered_start_tuples": len(covered),
        "covered_settings_with_translation": len(covered) * len(proof),
    }
    (RESULTS / "replay.json").write_text(json.dumps(verified, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({**verified, "elapsed_seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    replay()
