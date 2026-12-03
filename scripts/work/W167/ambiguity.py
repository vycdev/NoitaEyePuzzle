"""Certify a width-6 plaintext ambiguity from adjacent physical columns."""

import random
from collections import Counter

import gate
import replay
import solver


WIDTH = 6
BASELINE = 128
CONDITIONED = 12


def equal_pairs(text):
    return sum(text[i] == text[i + 1] for i in range(0, len(text) - 1, WIDTH))


def exchanged(text):
    changed = list(text)
    for i in range(0, len(text) - 1, WIDTH):
        changed[i], changed[i + 1] = changed[i + 1], changed[i]
    return "".join(changed)


def rival(plant, ciphertext):
    width, first, second = plant["key"]
    assert width == WIDTH
    key = [width, [1 - column if column in (0, 1) else column for column in first], second]
    original = plant["plaintext"]
    alternate = [exchanged(text) for text in original]
    observed = []
    for source, changed, ranks in zip(original, alternate, ciphertext):
        trial = gate.source_encode(changed, key)
        assert replay.encode(source, plant["key"]) == ranks
        assert replay.encode(changed, key) == trial
        mismatches = sum(left != right for left, right in zip(ranks, trial))
        assert mismatches == 2 * equal_pairs(source)
        observed.append(mismatches)
    changed = sum(a != b for row, other in zip(original, alternate) for a, b in zip(row, other))
    return key, alternate, observed, changed


def rngs(seed):
    outer = random.Random(seed)
    while True:
        yield random.Random(outer.getrandbits(256)), random.Random(outer.getrandbits(256))


def geometry():
    remaining = {}
    for width in solver.WIDTHS:
        # A physical grid makes the equal-height condition independent of tags.
        eligible = set(range(width - 1))
        for length in solver.LENGTHS:
            tape = list(range(length))
            heights = [len(tape[column::width]) for column in range(width)]
            eligible &= {i for i in range(width - 1) if heights[i] == heights[i + 1]}
        remaining[width] = sorted(eligible)
    assert remaining == {5: [], 6: [0]}
    return remaining


def spans(records):
    return [(row["rune"] - 1, row["start"], row["end"]) for row in records]


def run():
    timing = gate.load(gate.BULK / "development.json")
    timely = timing["case"]
    ranks = next(packet["ciphertext"] for packet in timing["packets"] if packet["id"] == timely["packet_ids"]["plant"])
    timing_rival, _, timing_mismatches, timing_changed = rival(timely, ranks)
    eligible = geometry()
    windows = gate.Windows(gate.runes(), 20, 23)
    per_body_cases = Counter()
    baseline_failures = []
    base_rngs = rngs(167033)
    for index in range(BASELINE):
        try:
            source, ranks = gate.draw_plant(WIDTH, windows, [], *next(base_rngs))
        except RuntimeError as error:
            baseline_failures.append([index + 1, str(error)])
            continue
        _, _, distance, changed = rival(source, ranks)
        assert changed
        per_body_cases[sum(distance)] += 1

    overlapping = spans(timely["source_windows"])
    control_receipt = gate.load(gate.RESULT / "tag_valid_controls.json")
    for case in control_receipt["cases"]:
        overlapping.extend(spans(case.get("source_windows", [])))
    conditioned_rngs = rngs(167034)
    totals, all_selections = [], []
    artifact = gate.load(gate.SCORE)
    for i in range(CONDITIONED):
        try:
            plant, ranks = gate.draw_plant(WIDTH, windows, overlapping, *next(conditioned_rngs),
                                           text_ok=lambda text: equal_pairs(text) == 0)
        except RuntimeError as error:
            totals.append({"case": i + 1, "construction_failure": str(error), "qualified": False})
            continue
        key, other, distance, changed = rival(plant, ranks)
        assert changed > 0 and not any(distance)
        assert replay.decode_all(ranks, key) == other
        packet = {"id": f"development-ambiguity-{i + 1}", "ciphertext": ranks}
        selected, time = gate.solve(packet)
        verified = gate.verify_packet(packet, selected, artifact)
        assert not verified["pass"] or verified["legal_plaintexts"] >= 2
        exact = selected.get("plaintext") == plant["plaintext"]
        row = {
            "case": i + 1, "planted_key": plant["key"], "ciphertext_equivalent_key": key,
            "source_windows": plant["source_windows"], "changed_plaintext_positions": changed,
            "natural_score": replay.score(plant["plaintext"], artifact["table"]),
            "alternative_score": replay.score(other, artifact["table"]),
            "selected_score": selected.get("score"), "selected_key": selected.get("key"),
            "status": selected["status"], "qualified": exact and selected["status"] == "selected",
            "exact_top_legal": exact, "replay": verified, "time": time,
        }
        totals.append(row)
        all_selections.append({"packet": packet, "plant": plant, "rival": other, "selection": selected})
        print(i + 1, "of", CONDITIONED, selected["status"], "exact top legal", exact, flush=True)
    qualifying = sum(row["qualified"] for row in totals)
    outputs = gate.seal(gate.BULK / "ambiguity_cases.json", all_selections)
    gate.seal(gate.RESULT / "adjacent_columns.json", {
        "utc": gate.now(), "equal_height_left_columns": eligible, "baseline_planned": BASELINE,
        "baseline_seed": 167033, "baseline_failures": baseline_failures,
        "baseline_mismatch_histogram": dict(per_body_cases), "baseline_exact_ambiguities": per_body_cases[0],
        "timing_rival_key": timing_rival, "timing_rival_mismatches_by_body": timing_mismatches,
        "timing_rival_plaintext_changes": timing_changed, "conditioned_seed": 167034,
        "conditioned_qualified": qualifying, "contrast_qualified": qualifying >= 10,
        "conditioned_cases": totals, "outputs": outputs,
    })
    print(qualifying, "conditioned cases resolved", flush=True)


if __name__ == "__main__":
    run()
