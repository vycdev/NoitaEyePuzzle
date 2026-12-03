#!/usr/bin/env python3
"""Audit shared rank omissions in the fixed period-four collision framing."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import signal
import subprocess
import sys
import time
from pathlib import Path

from translation import (common_class, direct_match, members, popcount, replay_witness, rotate,
                         subset_classes)


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from collision_period_inventory import encode, integral_choices
from corpus import triangles


OUT = ROOT / "results/work/W113"
HISTORICAL = ROOT / "results/coordinate_order_eye_v1/REPRESENTATION.json"
HISTORICAL_SHA = "45128c58c7477f781d61b632fe66d7f71876fa3b5321947d2fb0ae03694b9dd3"
OLD_PHASE_BOUND = ROOT / "results/collision_period_inventory_v1/RESULT.json"
CSV_INPUT = ROOT / "data/derived/trigrams.csv"
JSON_INPUT = ROOT / "data/derived/messages.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
ABBREVIATIONS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
OPPORTUNITIES = ((86,), (33,), (), (), (97,), (25, 60), (39, 54), (51,), (39, 55))
CAPS = {"controls": 90, "triples": 440, "pairs": 220}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def integral_masks(integrals, modulus, drift):
    occupied = [0] * 4
    for i, value in enumerate(integrals):
        rank = value - (i // 4) * drift
        if i % 2:
            rank = -rank
        occupied[i % 4] |= 1 << (rank % modulus)
    return tuple(occupied)


def direct_body(cipher, modulus, drift, raw):
    """Scalar unbumping and adjacent-sum inverse with key (D, 0, 0, 0)."""
    last_plain = 0
    occupied = [0] * 4
    last_cipher = None
    for i, (observed, before_bump) in enumerate(zip(cipher, raw)):
        assert (before_bump + (before_bump == last_cipher)) % modulus == observed
        key_value = drift if i % 4 == 0 else 0
        last_plain = (before_bump - last_plain - key_value) % modulus
        occupied[i % 4] |= 1 << last_plain
        last_cipher = observed
    return tuple(occupied)


def raw_choices(cipher, modulus):
    previous = None
    rows = []
    for observed in cipher:
        assert previous != observed
        if previous is not None and (previous + 1) % modulus == observed:
            rows.append((observed, previous))
        else:
            rows.append((observed,))
        previous = observed
    return itertools.product(*rows)


def union_masks(choices, path):
    merged = [0] * 4
    for options, option_index in zip(choices, path):
        for phase, mask in enumerate(options[option_index]):
            merged[phase] |= mask
    return tuple(merged)


def placements(tapes, modulus):
    """Yield every drift/path and both independently built phase inventories."""
    integrals = [integral_choices(tape, modulus)[0] for tape in tapes]
    raws = [list(raw_choices(tape, modulus)) for tape in tapes]
    assert list(map(len, integrals)) == list(map(len, raws))
    paths = list(itertools.product(*(range(len(options)) for options in raws)))
    for drift in range(modulus):
        primary = [[integral_masks(row, modulus, drift) for row in options]
                   for options in integrals]
        replay = [[direct_body(tape, modulus, drift, row) for row in options]
                  for tape, options in zip(tapes, raws)]
        for path in paths:
            occupied = union_masks(primary, path)
            independent = union_masks(replay, path)
            for phase, mask in enumerate(occupied):
                shift = drift if phase % 2 else -drift
                assert rotate(mask, shift, modulus) == independent[phase]
            yield drift, path, occupied, independent


def check_rung(occupied, independent, size, modulus):
    universe = (1 << modulus) - 1
    pattern = common_class([universe ^ mask for mask in occupied], size, modulus)
    direct = direct_match([universe ^ mask for mask in independent], size, modulus)
    assert (pattern is not None) == direct
    return pattern


def verify_witness(occupied, independent, pattern, modulus, drift):
    result = replay_witness(occupied, pattern, modulus)
    union = set()
    for phase, mask in enumerate(independent):
        gauge = drift if phase % 2 else -drift
        shift = result["phase_shifts"][phase] - gauge
        union.update((rank + shift) % modulus for rank in members(mask))
    assert len(union) == result["occupied_union_size"]
    assert sorted(set(range(modulus)) - union) == result["all_omitted_ranks"]
    assert set(pattern).isdisjoint(union)
    return result


def words(alphabet, length):
    return (word for word in itertools.product(alphabet, repeat=length)
            if all(left != right for left, right in zip(word, word[1:])))


def tiny_controls():
    results = []
    for modulus in (3, 5, 7):
        packet_count = comparisons = 0
        successes = {2: 0, 3: 0}
        one_body = ((word,) for word in words(range(modulus), 5))
        four_cells = tuple(words((0, 1, modulus - 1), 4))
        two_bodies = ((left, right) for left, right in itertools.product(four_cells, repeat=2)
                      if left[0] == right[0])
        for tapes in itertools.chain(one_body, two_bodies):
            packet_count += 1
            for _, _, primary, independent in placements(tapes, modulus):
                comparisons += 1
                for size in successes:
                    successes[size] += check_rung(primary, independent, size, modulus) is not None
        pair_count = 0
        for left, right in itertools.product(range(1 << modulus), repeat=2):
            left_ranks = set(members(left))
            right_ranks = tuple(members(right))
            for size in (2, 3):
                a = subset_classes(left, size, modulus)
                b = subset_classes(right, size, modulus)
                literal = any(len(left_ranks & {(x + t) % modulus for x in right_ranks}) >= size
                              for t in range(modulus))
                assert bool(a & b) == literal
                pair_count += 1
        results.append({"modulus": modulus, "packets": packet_count,
                        "drift_path_comparisons_per_rung": comparisons,
                        "survivors": successes, "pair_size_comparisons": pair_count})
    return results


def distributed_plaintexts(rng, used, phase_complete):
    def samples(length):
        draw = list(used)
        rng.shuffle(draw)
        draw.extend(rng.choices(used, k=length - len(draw)))
        return draw

    n_bodies, length = 9, 128
    if not phase_complete:
        cells = samples(n_bodies * length)
        return [cells[start:start + length] for start in range(0, len(cells), length)]
    columns = [samples(n_bodies * length // 4) for _ in range(4)]
    return [[columns[i % 4][m * (length // 4) + i // 4] for i in range(length)]
            for m in range(n_bodies)]


def independently_encode(plain, scale, key, initial, modulus):
    raw = [(scale * (first + second) + key[i % 4]) % modulus
           for i, (first, second) in enumerate(zip([initial] + plain, plain))]
    cipher = raw[:1]
    for value in raw[1:]:
        cipher.append((value + int(value == cipher[-1])) % modulus)
    return tuple(cipher)


def translate_rank_mask(mask, shift, modulus):
    return sum(1 << ((rank + shift) % modulus) for rank in members(mask))


def planted_controls():
    modulus, universe = 83, (1 << 83) - 1
    trials = []
    for case in range(8):
        seed = 1138300 + case
        rng = random.Random(seed)
        size = 3 + case % 2
        omissions = set(rng.sample(range(modulus), size))
        used = sorted(set(range(modulus)) - omissions)
        scale = rng.randrange(1, modulus)
        key = tuple(rng.randrange(modulus) for _ in range(4))
        initial = rng.randrange(modulus)
        partial = [sum((-1) ** r * key[r] for r in range(end + 1)) % modulus
                   for end in range(4)]
        drift = partial[-1]
        phase_complete = case < 4
        plains = distributed_plaintexts(rng, used, phase_complete)
        assert set().union(*map(set, plains)) == set(used)
        occupied = [0] * 4
        independent = [0] * 4
        true_occupied = [set() for _ in range(4)]
        true_bumps = 0
        for plain in plains:
            cipher, bumps = encode(plain, key, modulus, scale, initial)
            assert cipher == independently_encode(plain, scale, key, initial, modulus)
            raw = tuple((value - had_bump) % modulus for value, had_bump in zip(cipher, bumps))
            integral = tuple(sum((-1) ** j * raw[j] for j in range(i + 1)) % modulus
                             for i in range(len(raw)))
            for phase, mask in enumerate(integral_masks(integral, modulus, drift)):
                occupied[phase] |= mask
            for phase, mask in enumerate(direct_body(cipher, modulus, drift, raw)):
                independent[phase] |= mask
            for phase in range(4):
                true_occupied[phase].update((scale * x) % modulus for x in plain[phase::4])
            true_bumps += sum(bumps)
        for phase, mask in enumerate(occupied):
            shift = (-1) ** (phase + 1) * (scale * initial + partial[phase])
            assert set(members(translate_rank_mask(mask, shift, modulus))) == true_occupied[phase]
        grades = {}
        for rung in (size - 1, size, size + 1):
            pattern = check_rung(occupied, independent, rung, modulus)
            grades[rung] = pattern is not None
            if pattern is not None:
                verify_witness(occupied, independent, pattern, modulus, drift)
        assert grades[size - 1] and grades[size]
        if phase_complete:
            assert all(len(phase) == modulus - size for phase in true_occupied)
            assert not grades[size + 1]
            complements = [universe ^ mask for mask in occupied]
            # One equal-size phase is replaced by a provably different cyclic shape.
            wrong = next(sum(1 << rank for rank in pattern)
                         for pattern in itertools.combinations(range(modulus), size)
                         if not direct_match([complements[0], sum(1 << rank for rank in pattern)],
                                             size, modulus))
            complements[1] = wrong
            assert not direct_match(complements, size, modulus)
            assert common_class(complements, size, modulus) is None
        trials.append({"seed": seed, "phase_complete": phase_complete,
                       "planted_omissions": size, "cipher_events": 1152, "true_bumps": true_bumps,
                       "occupied_counts_by_phase": list(map(len, true_occupied)),
                       "survives_by_rung": grades})
    return trials


def input_tapes():
    historical, derived_json, derived_csv = (path.read_bytes()
                                             for path in (HISTORICAL, JSON_INPUT, CSV_INPUT))
    assert sha(historical) == HISTORICAL_SHA
    reference = json.loads(historical)["body_rows"]
    saved = json.loads(derived_json)["messages"]
    reader = iter(csv.DictReader(derived_csv.decode("utf-8").splitlines()))
    tapes = []
    markers = []
    for name in NAMES:
        message = saved[name]
        physical = triangles(message["rows"])
        assert physical == message["trigrams"]
        row_tape = []
        for cell in physical:
            row = next(reader)
            digits = row["digits_base5"]
            revalued = int(digits, 5)
            assert row["message"] == name and int(row["index"]) == cell["index"]
            assert int(row["row_pair"]) == cell["row_pair"] and row["type"] == cell["type"]
            assert list(map(int, digits)) == cell["digits"]
            assert revalued == int(row["value"]) == cell["value"]
            row_tape.append(revalued)
        assert row_tape == message["values"]
        markers.append(row_tape[0])
        tapes.append(tuple(row_tape[1:]))
    assert next(reader, None) is None
    assert len(reference) == 8
    for index, (name, body) in enumerate(reference):
        normalized = "".join(c for c in name.lower() if c.isalnum())
        assert normalized in (NAMES[index], ABBREVIATIONS[index].lower())
        assert tuple(body) == tapes[index], "Historical chart differs from raw forward values."
    for tape, expected in zip(tapes, OPPORTUNITIES):
        assert tuple(i for i in range(1, len(tape))
                     if (tape[i - 1] + 1) % 83 == tape[i]) == expected
    assert sum(map(len, tapes[:8])) == 914 and sum(map(len, tapes)) == 1027
    return tapes, {"historic_packet_sha256": sha(historical), "derived_json_sha256": sha(derived_json),
                   "derived_csv_sha256": sha(derived_csv), "physical_trigrams_verified": 1036,
                   "removed_opening_trigrams_in_natural_order": markers}


def screen_arm(tapes, size, phase_bound_reference=None):
    by_drift = [0] * 83
    old_phase_bound = [83] * 83
    path_flags = bytearray()
    witness = None
    for drift, path, occupied, independent in placements(tapes, 83):
        pattern = check_rung(occupied, independent, size, 83)
        old_phase_bound[drift] = min(old_phase_bound[drift], max(map(popcount, occupied)))
        path_flags.append(pattern is not None)
        if pattern is not None:
            by_drift[drift] += 1
            if witness is None:
                witness = verify_witness(occupied, independent, pattern, 83, drift)
                witness.update({"drift": drift, "body_path_indices": list(path),
                                "occupied_counts_by_phase": list(map(popcount, occupied))})
    path_count = 2 ** sum(map(len, OPPORTUNITIES[:len(tapes)]))
    assert len(path_flags) == 83 * path_count
    if phase_bound_reference is not None:
        assert old_phase_bound == phase_bound_reference
    return {"body_order": ABBREVIATIONS[:len(tapes)], "body_lengths": list(map(len, tapes)),
            "bump_opportunities": OPPORTUNITIES[:len(tapes)], "drifts": 83,
            "bump_paths_per_drift": path_count, "drift_path_count": len(path_flags),
            "survivors": sum(by_drift), "survivors_by_drift": by_drift,
            "survivor_flags_sha256": sha(path_flags), "saved_witness": witness,
            "phase_only_bound_by_drift": old_phase_bound, "minimum_phase_only_bound": min(old_phase_bound)}


def execute(stage, source_hashes):
    if stage == "controls":
        return {"tiny": tiny_controls(), "plants": planted_controls(), "equal_size_negative_controls": 4}
    controls = json.loads((OUT / "controls.json").read_text())
    assert controls["status"] == "complete" and controls["source_sha256"] == source_hashes
    if stage == "pairs":
        triples = json.loads((OUT / "triples.json").read_text())
        assert triples["status"] == "complete" and triples["source_sha256"] == source_hashes
        assert any(not row["survivors"] for row in triples["arms"].values())
    tapes, framing = input_tapes()
    size = 3 if stage == "triples" else 2
    old = json.loads(OLD_PHASE_BOUND.read_text())["phase_bound_by_drift"]
    return {"omission_rung": size, "framing": framing,
            "arms": {"historical_eight": screen_arm(tapes[:8], size, old),
                     "extension_nine": screen_arm(tapes, size)}}


def cap_expired(_signal, _frame):
    raise TimeoutError("CPU budget exhausted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=CAPS)
    stage = parser.parse_args().stage
    assert __debug__, "Run with assertions enabled."
    source_hashes = {path.relative_to(ROOT).as_posix(): sha(path.read_bytes())
                     for path in (Path(__file__).resolve(), Path(__file__).with_name("translation.py").resolve(),
                                  ROOT / "scripts/collision_period_inventory.py", ROOT / "scripts/corpus.py")}
    timer = time.process_time()
    started = utc()
    signal.signal(signal.SIGPROF, cap_expired)
    signal.setitimer(signal.ITIMER_PROF, CAPS[stage])
    try:
        content = execute(stage, source_hashes)
        status = "complete"
    except TimeoutError:
        content = {}
        status = "UNKNOWN_cpu_cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    receipt = {"stage": stage, "status": status, "started_utc": started, "finished_utc": utc(),
               "cpu_seconds": round(time.process_time() - timer, 3),
               "cpu_cap_seconds": CAPS[stage], "source_sha256": source_hashes, **content}
    with (OUT / f"{stage}.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")
    print(f"{stage} {status} in {receipt['cpu_seconds']} CPU seconds", flush=True)


if __name__ == "__main__":
    main()
