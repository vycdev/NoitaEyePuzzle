"""Reproduce the W105 structural screen and its controls."""

import csv
from collections import Counter
from itertools import product
import hashlib
import json
from pathlib import Path
import random
import sys

import cut_model as model
import independent


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from breadth_fractionation import encode as legacy_encode

WIDTHS = range(2, 33)
PLANTED = (2, 3, 5, 7, 9, 12, 15, 18, 21, 24, 28, 32)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
RESULTS = ROOT / "results" / "work" / "W105"


def unpack(mask):
    return frozenset(bit.bit_length() - 1 for bit in model.bits(mask))


def collect(bodies, width, budget, radix=5):
    projected, second = [], []
    for digits in bodies:
        primary, checked = [], []
        for phase in range(3 * width):
            budget.check()
            candidate = model.project(digits, width, phase, radix)
            reference = independent.project(digits, width, phase, radix)
            assert unpack(candidate.complete) == reference.complete
            assert unpack(candidate.forced) == reference.forced
            assert frozenset(map(unpack, candidate.partial)) == reference.domains
            primary.append(candidate)
            checked.append(reference)
        projected.append(primary)
        second.append(checked)
    return projected, second


def check_witness(bodies, width, cap, witness, radix=5):
    assert len(witness["catalogue"]) <= cap
    assert len(bodies) == len(witness["phases"])
    return sum(
        independent.replay(digits, width, phase, witness["catalogue"], radix)
        for digits, phase in zip(bodies, witness["phases"])
    )


def inspect_width(bodies, width, cap, budget, digest=None):
    projected, second = collect(bodies, width, budget)
    witness, counts = model.solve(projected, cap, budget)
    assert (witness is not None) == independent.feasible(second, cap, budget)
    row = {
        "width": width,
        "complete_minima": [min(model.count_bits(row.complete) for row in body) for body in projected],
        "forced_minima": [min(model.count_bits(row.forced) for row in body) for body in projected],
        **counts,
        "witness": witness,
    }
    if witness:
        row["verified_source_columns"] = check_witness(bodies, width, cap, witness)
    if digest is not None:
        for body in projected:
            for candidate in body:
                # The record is fixed field order: complete set, forced set,
                # number of partial domains, then their masks in integer order.
                digest.update(candidate.complete.to_bytes(16, "little"))
                digest.update(candidate.forced.to_bytes(16, "little"))
                digest.update(len(candidate.partial).to_bytes(2, "little"))
                for domain_mask in candidate.partial:
                    digest.update(domain_mask.to_bytes(16, "little"))
    return row


def inspect_packet(bodies, widths, cap, budget, digest=None):
    rows = []
    for width in widths:
        try:
            rows.append(inspect_width(bodies, width, cap, budget, digest))
        except model.Capped:
            break
    return rows


def tiny_controls(budget):
    cases = {n: [bytes(digits) for digits in product(range(2), repeat=n)]
             for n in range(1, 7)}
    totals = Counter()
    for width in (2, 3):
        samples = {
            digits: collect([digits], width, budget, 2)
            for digits_list in cases.values() for digits in digits_list
        }
        for cap in (1, 2):
            budget.check()
            any_phase, fixed_phase = independent.literal_oracle(width, cap)
            for digits, (projected, second) in samples.items():
                for left, right in zip(projected[0], second[0]):
                    witness, _ = model.solve([[left]], cap, budget)
                    expected = bool(fixed_phase[len(digits)].get((left.phase, digits), 0))
                    assert expected == bool(witness) == independent.feasible([[right]], cap, budget)
                    totals["fixed_phase"] += 1
                witness, _ = model.solve(projected, cap, budget)
                expected = bool(any_phase[len(digits)].get(digits, 0))
                assert expected == bool(witness) == independent.feasible(second, cap, budget)
                totals["free_phase_singles"] += 1
                if witness:
                    check_witness([digits], width, cap, witness, radix=2)
            for first_length, second_length in product((3, 6), repeat=2):
                for first, last in product(cases[first_length], cases[second_length]):
                    one = any_phase[first_length].get(first, 0)
                    two = any_phase[second_length].get(last, 0)
                    primary = samples[first][0] + samples[last][0]
                    checked = samples[first][1] + samples[last][1]
                    witness, _ = model.solve(primary, cap, budget)
                    expected = bool(one & two)
                    assert expected == bool(witness) == independent.feasible(checked, cap, budget)
                    totals["free_phase_pairs"] += 1
                    if witness:
                        totals["feasible_pairs"] += 1
                        check_witness([first, last], width, cap, witness, radix=2)
                    elif one and two:
                        totals["only_individually_feasible"] += 1
    assert totals["only_individually_feasible"] > 0

    phase = 4
    for digits, expected in ((bytes([1] * 6), True), (bytes([0, 0, 0, 1, 0, 1]), False)):
        projected = model.project(digits, 2, phase, 2)
        assert projected.forced == projected.complete == 0
        witness, counts = model.solve([[projected]], 1, budget)
        assert bool(witness) == expected
        if witness:
            assert witness["catalogue"] == [7]
            assert counts["completion_nodes"] >= 2
            check_witness([digits], 2, 1, witness, radix=2)
        totals["explicit_partial_only"] += 1

    # One fully observed column can occur in a block with both ends clipped.
    projected = model.project(bytes([1, 0, 0, 1, 0, 0, 1]), 3, 1, 2)
    assert projected.complete == 0 and unpack(projected.forced) == {7}
    totals["explicit_complete_column_in_clipped_block"] = 1
    return dict(totals)


def make_plants(case, width, size):
    rng = random.Random(105000 + case)
    catalogue = rng.sample(range(125), size)
    planted_bodies, phases = [], []
    source_replayed = 0
    for j, length in enumerate(LENGTHS):
        phase = 1 + ((11 * case + 7 * j) % (3 * width - 1))
        columns = width * ((phase + 3 * length + 3 * width - 1) // (3 * width))
        source = rng.choices(catalogue, k=columns)
        serialized = bytes(legacy_encode(source, width))
        assert serialized == independent.serialize(source, width)
        planted_bodies.append(serialized[phase:phase + 3 * length])
        phases.append(phase)
        source_replayed += columns
    return planted_bodies, {"phases": phases, "catalogue": catalogue}, source_replayed


def run_controls(budget):
    tiny = tiny_controls(budget)
    packets = []
    for case, width in enumerate(PLANTED):
        size = 27 if case % 2 == 0 else 30
        bodies, truth, source_columns = make_plants(case, width, size)
        assert check_witness(bodies, width, size, truth) == source_columns
        shuffle = random.Random(105100 + case)
        null_bodies = []
        for body in bodies:
            digits = list(body)
            shuffle.shuffle(digits)
            assert Counter(digits) == Counter(body)
            assert bytes(digits) != body
            null_bodies.append(bytes(digits))
        plant_rows = inspect_packet(bodies, WIDTHS, 30, budget)
        null_rows = inspect_packet(null_bodies, WIDTHS, 30, budget)
        if len(plant_rows) != len(WIDTHS) or len(null_rows) != len(WIDTHS):
            raise model.Capped
        own_cap = inspect_width(bodies, width, size, budget) if size != 30 else plant_rows[width - 2]
        assert own_cap["witness"]
        packets.append({
            "case": case,
            "planted_width": width,
            "planted_catalogue_size": size,
            "planted_phases": truth["phases"],
            "planted_columns_replayed": source_columns,
            "plant_widths": [row["width"] for row in plant_rows if row["witness"]],
            "shuffle_widths": [row["width"] for row in null_rows if row["witness"]],
            "plant_witnesses": [row for row in plant_rows if row["witness"]],
            "shuffle_witnesses": [row for row in null_rows if row["witness"]],
            "own_cap_witness": own_cap["witness"],
            "null_lowest_largest_complete_minimum": min(max(row["complete_minima"]) for row in null_rows),
        })
    return {"tiny": tiny, "packets": packets, "seconds_cpu_through_controls": budget.elapsed()}


def load_eyes():
    json_path = ROOT / "data" / "derived" / "messages.json"
    csv_path = ROOT / "data" / "derived" / "trigrams.csv"
    json_bytes = json_path.read_bytes()
    csv_bytes = csv_path.read_bytes()
    messages = json.loads(json_bytes)["messages"]
    assert set(messages) == set(NAMES)
    records = {name: [] for name in NAMES}
    for row in csv.DictReader(csv_bytes.decode("utf-8").splitlines()):
        saved = records[row["message"]]
        assert int(row["index"]) == len(saved)
        raw_digits = row["digits_base5"]
        assert len(raw_digits) == 3 and set(raw_digits) <= set("01234")
        digits = bytes(map(int, raw_digits))
        assert int(row["value"]) == int(raw_digits, 5)
        saved.append(digits)
    bodies = []
    assert len(NAMES) == len(LENGTHS)
    for name, length in zip(NAMES, LENGTHS):
        json_trigrams = messages[name]["trigrams"]
        assert len(json_trigrams) == len(records[name]) == length + 1
        for index, (saved, json_record) in enumerate(zip(records[name], json_trigrams)):
            assert json_record["index"] == index
            assert bytes(json_record["digits"]) == saved
            a, b, c = saved
            assert json_record["value"] == messages[name]["values"][index] == 25 * a + 5 * b + c
        assert records[name][1] == bytes((2, 3, 1))
        bodies.append(b"".join(records[name][1:]))
    hashes = {
        str(json_path.relative_to(ROOT)): hashlib.sha256(json_bytes).hexdigest(),
        str(csv_path.relative_to(ROOT)): hashlib.sha256(csv_bytes).hexdigest(),
    }
    return bodies, hashes


def save(path, result):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")


def main():
    if sys.argv[1:] == ["--eye-only"]:
        controls = json.loads((RESULTS / "CONTROLS.json").read_text())
        assert tuple(row["planted_width"] for row in controls["packets"]) == PLANTED
        assert all(row["planted_width"] in row["plant_widths"] for row in controls["packets"])
        controls_cpu = controls["seconds_cpu_through_controls"]
        budget = model.Budget(1200 - controls_cpu)
        previous_cpu = controls_cpu
    elif not sys.argv[1:]:
        budget = model.Budget(1200)
        controls = run_controls(budget)
        save(RESULTS / "CONTROLS.json", controls)
        previous_cpu = 0
        print("Controls independently verified.", flush=True)
    else:
        raise SystemExit("usage: run.py [--eye-only]")

    bodies, hashes = load_eyes()
    digest = hashlib.sha256()
    before = budget.elapsed()
    eye = inspect_packet(bodies, WIDTHS, 30, budget, digest)
    result = {
        "menu_widths": list(WIDTHS),
        "body_order": list(NAMES),
        "body_trigram_lengths": list(LENGTHS),
        "theoretical_offset_tuples": sum((3 * width)**len(bodies) for width in WIDTHS),
        "offset_projections_checked": len(bodies) * sum(3 * row["width"] for row in eye),
        "input_sha256": hashes,
        "projection_stream_sha256": digest.hexdigest(),
        "rows": eye,
        "unknown_widths": list(WIDTHS[len(eye):]),
        "seconds_cpu_eye": budget.elapsed() - before,
        "seconds_cpu_combined": previous_cpu + budget.elapsed(),
    }
    save(RESULTS / "EYE.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
