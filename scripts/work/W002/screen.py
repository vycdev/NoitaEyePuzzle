"""W002 sparse collision-bump screen on a marker-selected common clock."""

import argparse
from collections import defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import sys
from time import perf_counter


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import collision_sparse_trio_probe as legacy
import replay


INPUT = ROOT / "data/derived/messages.json"
RESULTS = ROOT / "results/work/W002"
NAMES = legacy.TRIO
MODULUS = legacy.MODULUS
RANKS = legacy.FROZEN_Q
SURVIVOR = legacy.SURVIVOR
TINY_SEED = 2145002
PLANT_SEED = 2145003
ZERO = (0, 0, 0)
PLANT_STARTS = ((0, 1, 2), (1, 2, 3), (2, 3, 0), (3, 0, 1))
PLANT_SCALES = (1, 2, 12, 82)
PLANT_LENGTHS = (100, 103, 109)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def sources():
    return {path.relative_to(ROOT).as_posix(): sha256(path.read_bytes())
            for path in map(Path, (__file__, legacy.__file__, replay.__file__))}


def write_json(name, data):
    (RESULTS / name).write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


def local_prefixes(bodies, modulus):
    return {name: legacy.prefix_records(body, modulus) for name, body in zip(NAMES, bodies)}


def clock_interval(rows, starts):
    return max(starts), min(d + len(rows[name]) for name, d in zip(NAMES, starts))


def failures_at_scale(rows, starts, inverse, ranks, modulus):
    first, stop = clock_interval(rows, starts)
    aligned = {name: rows[name][first - d:stop - d] for name, d in zip(NAMES, starts)}
    centers = legacy.ordinary_centers(aligned, inverse, ranks, modulus, stop - first)
    for name, d in zip(NAMES, starts):
        if d % 2:
            centers[name] = [{-value % modulus for value in row} for row in centers[name]]
    return legacy.phase_failures(centers, modulus)


def menu(rows, starts, ranks, modulus):
    return (failures_at_scale(rows, starts, inverse, ranks, modulus) for inverse in range(1, modulus))


def no_double_stream(length, modulus, rng):
    values = [rng.randrange(modulus)]
    for _ in range(length - 1):
        values.append((values[-1] + rng.randrange(1, modulus)) % modulus)
    return values


def tiny_controls():
    rng = random.Random(TINY_SEED)
    grids = settings = survivor_settings = 0
    for modulus, ranks in ((3, (0, 2)), (5, (0, 2)), (7, (0, 3, 5))):
        for starts in product(range(4), repeat=3):
            bodies = [no_double_stream(length, modulus, rng) for length in (7, 8, 9)]
            rows = local_prefixes(bodies, modulus)
            independent = [replay.raw_prefix_sums(body, d, modulus) for body, d in zip(bodies, starts)]
            for inverse, grid in enumerate(menu(rows, starts, ranks, modulus), start=1):
                direct = replay.direct_tiny_failures(bodies, starts, inverse, ranks, modulus)
                independent_centers = replay.common_centers(independent, starts, inverse, ranks, modulus)
                assert grid == direct == replay.offset_failures(independent_centers, modulus)
                grids += 1
                settings += len(grid)
                survivor_settings += grid.count(SURVIVOR)
    inconsistent = [({0}, {0}, {0}), ({0}, {1}, {0})]
    direct_grid = dict(zip(NAMES, map(list, zip(*inconsistent))))
    failures = legacy.phase_failures(direct_grid, 5)
    assert failures == legacy.direct_first_failures(direct_grid, 5)
    assert failures == replay.offset_failures(inconsistent, 5)
    assert SURVIVOR not in failures
    return {"seed": TINY_SEED, "all_three_implementations_agree": True,
            "grids": grids, "settings": settings, "surviving_settings": survivor_settings,
            "inconsistent_fixture_rejections": len(failures)}


def plant_cohort():
    rng = random.Random(PLANT_SEED)
    for number, (a, starts) in enumerate(zip(PLANT_SCALES, PLANT_STARTS)):
        inverse = pow(a, -1, MODULUS)
        key = rng.sample(range(MODULUS), 4)
        key_sum = [0]
        for t in range(max(starts) + max(PLANT_LENGTHS)):
            key_sum.append((key_sum[-1] + inverse * replay.sign(t) * key[t % 4]) % MODULUS)
        markers = [28 + d for d in starts]
        bodies, offsets, corrections = [], [], []
        first_corrections = []
        for index, (length, marker) in enumerate(zip(PLANT_LENGTHS, markers)):
            d = marker % 4
            plain = rng.choices(RANKS, k=length)
            initial_plain = rng.choice(RANKS)
            first_raw = (a * (plain[0] + initial_plain) + key[d]) % MODULUS
            initial_cipher = first_raw
            if index != number % 3:
                initial_cipher = (first_raw + rng.randrange(1, MODULUS)) % MODULUS
            body, bumps = legacy.literal_encode(plain, a, key[d:] + key[:d],
                                                initial_plain, initial_cipher, MODULUS)
            assert bumps[0] == (index == number % 3)
            offset = (replay.sign(d) * (initial_plain + inverse * bumps[0]) - key_sum[d]) % MODULUS
            prefix_sum = 0
            previous_plain, previous_cipher = initial_plain, initial_cipher
            possible_sums = replay.raw_prefix_sums(body, d, MODULUS)
            for i, (rank, output, bump) in enumerate(zip(plain, body, bumps)):
                t = i + d
                raw = (a * (rank + previous_plain) + key[t % 4]) % MODULUS
                assert bump == (raw == previous_cipher)
                assert output == (raw + bump) % MODULUS
                prefix_sum = (prefix_sum + replay.sign(t) * (output if i == 0 else raw)) % MODULUS
                assert prefix_sum in possible_sums[i]
                actual_center = (inverse * prefix_sum - replay.sign(t) * rank) % MODULUS
                assert actual_center == (offset + key_sum[t + 1]) % MODULUS
                previous_plain, previous_cipher = rank, output
            bodies.append(body)
            offsets.append(offset)
            corrections.append(sum(bumps))
            first_corrections.append(bumps[0])
        west, east = ((offset - offsets[0]) % MODULUS for offset in offsets[1:])
        rows = local_prefixes(bodies, MODULUS)
        true_counts, zero_counts = [], []
        for s, (true_grid, zero_grid) in enumerate(zip(menu(rows, starts, RANKS, MODULUS),
                                                        menu(rows, ZERO, RANKS, MODULUS)), start=1):
            if s == inverse:
                assert true_grid[west * MODULUS + east] == SURVIVOR
            true_counts.append(true_grid.count(SURVIVOR))
            zero_counts.append(zero_grid.count(SURVIVOR))
        yield {"markers": markers, "starts": starts, "scale": a, "inverse_scale": inverse,
               "key": key, "body_lengths": PLANT_LENGTHS, "first_bumps": first_corrections,
               "bumps": corrections, "true_offsets": [0, west, east],
               "true_center_and_offset_passed": True, "true_survivors": sum(true_counts),
               "phase_zero_survivors": sum(zero_counts),
               "phase_zero_true_scale_survivors": zero_counts[inverse - 1],
               "settings_each_framing": (MODULUS - 1) * MODULUS**2}


def controls():
    start = perf_counter()
    RESULTS.mkdir(parents=True, exist_ok=True)
    tiny = tiny_controls()
    plants = list(plant_cohort())
    receipt = {"sources_sha256": sources(), "passed": True, "tiny": tiny,
               "plant_seed": PLANT_SEED, "plants": plants}
    write_json("controls.json", receipt)
    print(json.dumps({**receipt, "elapsed_seconds": round(perf_counter() - start, 3)}))


def eye():
    start = perf_counter()
    controls_bytes = (RESULTS / "controls.json").read_bytes()
    calibration = json.loads(controls_bytes)
    assert calibration["passed"] and calibration["sources_sha256"] == sources()
    source = INPUT.read_bytes()
    messages = json.loads(source)["messages"]
    tapes = [messages[name]["values"] for name in NAMES]
    markers = tuple(tape[0] for tape in tapes)
    marker_starts = tuple(marker % 4 for marker in markers)
    bodies = [tape[1:] for tape in tapes]
    assert all(0 <= value < MODULUS for tape in tapes for value in tape)
    assert all(x != y for body in bodies for x, y in zip(body, body[1:]))
    rows = local_prefixes(bodies, MODULUS)

    groups = defaultdict(list)
    for starts in product(range(4), repeat=3):
        minimum = min(starts)
        normalized = tuple(d - minimum for d in starts)
        groups[normalized].append(starts)

    grids = []
    marker_proof = bytearray()
    marker_survivors = 0
    for representative, covered_starts in groups.items():
        is_marker_grid = marker_starts in covered_starts
        starts = marker_starts if is_marker_grid else representative
        first, stop = clock_interval(rows, starts)
        trials = []
        for failures in menu(rows, starts, RANKS, MODULUS):
            survivors = failures.count(SURVIVOR)
            last_rejection = max((i for i in failures if i != SURVIVOR), default=-1)
            trials.append([sha256(failures), survivors, last_rejection + 1])
            if is_marker_grid:
                marker_proof.extend(failures)
                marker_survivors += survivors
        grids.append({"starts": starts, "covered_starts": covered_starts,
                      "common_clock_range": [first, stop - 1],
                      "survivors": sum(row[1] for row in trials), "per_scale": trials})

    menu_size = (MODULUS - 1) * MODULUS**2
    assert len(marker_proof) == menu_size
    assert len(grids) == 37
    (RESULTS / "marker-first-rejections.bin").write_bytes(marker_proof)
    receipt = {
        "input": INPUT.relative_to(ROOT).as_posix(), "input_sha256": sha256(source),
        "controls_sha256": sha256(controls_bytes), "sources_sha256": sources(),
        "trio": NAMES, "modulus": MODULUS, "ranks": RANKS,
        "markers": markers, "marker_starts": marker_starts,
        "body_lengths": list(map(len, bodies)), "settings_per_grid": menu_size,
        "proof_format": "inverse_scale=1..82, then W1_offset*83+E2_offset; byte is first empty common-clock index from max(starts), 255 survives",
        "marker_proof_sha256": sha256(marker_proof), "marker_survivors": marker_survivors,
        "per_scale_format": "inverse scales in ascending order; [proof SHA256, survivor count, prefix covering rejections]",
        "enumerated_settings": len(grids) * menu_size,
        "covered_settings_with_translation": 4**3 * menu_size,
        "enumerated_survivors": sum(grid["survivors"] for grid in grids),
        "covered_survivors_with_translation": sum(len(grid["covered_starts"]) * grid["survivors"] for grid in grids),
        "representative_grids": grids,
    }
    write_json("eye.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "representative_grids"}
                     | {"elapsed_seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    stage = parser.parse_args().stage
    if stage == "controls":
        controls()
    else:
        eye()
