"""Run the frozen W253 controls and Eye menu with independent checks."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import random
from string import ascii_uppercase
from time import perf_counter

import replay
from screen import (
    ARMS, FLOOR, FORM_IDS, FORMS, MARKER, PANELS, RESULTS, ROOT, STEM,
    Arm, common_prefix, evaluate, normalize, read_direct,
)


CONTROL_SEED = 253226611
DECOY_SEED = 253226612
DECOYS = 199
CONTROL_PAIRS = ((0, 1), (1, 2), (2, 3), (3, 1))


@dataclass(frozen=True)
class PlantPlan:
    arm: Arm
    target: tuple
    cut: int
    common: int
    eligible: tuple


def write_json(name, data):
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    assert len(text.encode()) < 2 ** 20
    (RESULTS / name).write_text(text)


def run_arm(bodies, raw, original_forms, arm):
    forms = normalize(original_forms, arm)
    direct = evaluate(bodies, forms, arm)
    independent = replay.evaluate(raw, original_forms, arm)
    assert direct == independent, arm.name
    assert (len(direct.local), len(direct.training), len(direct.pairs)) == (36, 24, 216)
    return direct


def plan_controls():
    plans = []
    for arm_index, arm in enumerate(ARMS):
        forms = normalize(FORMS, arm)
        for k, (left, right) in enumerate(CONTROL_PAIRS):
            first = (arm_index + k) % 6
            second = 6 + (arm_index + k) % 3
            cut = len(forms[left]) * 2 // 3
            common = common_prefix(forms[left], forms[right])
            known = set(forms[left][:cut]) & set(ascii_uppercase)
            eligible = tuple(i for i, letter in enumerate(forms[right]) if i >= common and letter in known)
            assert len({forms[right][i] for i in eligible}) >= FLOOR
            plans.append(PlantPlan(arm, (first, left, second, right), cut, common, eligible))
    return plans


def add_raw_header(bodies):
    return tuple((124, *body) for body in bodies)


def plant_bodies(arm, target, rng):
    forms = normalize(FORMS, arm)
    alphabet = sorted(set("".join(forms)))
    names = [name for name in alphabet if arm.start or name != "I"]
    labels = [i for i in range(83) if i != MARKER]
    chart = dict(zip(names, rng.sample(labels, len(names))))
    if not arm.start:
        chart["I"] = MARKER
    filler = sorted(set(labels).difference(chart.values()))
    first, left, second, right = target
    planted_forms = {first: forms[left], second: forms[right]}
    bodies = []
    for panel in range(9):
        word = planted_forms.get(panel, "")
        prefix = [MARKER] if arm.start or not word else []
        encoded = [*prefix, *(chart[letter] for letter in word)]
        assert encoded[0] == MARKER
        while len(encoded) < 64:
            encoded.append(rng.choice([x for x in filler if x != encoded[-1]]))
        bodies.append(tuple(encoded))
    return forms, chart, tuple(bodies)


def qualified(evaluation):
    return [key for key, trial in evaluation.pairs.items()
            if trial.exact and trial.independent_correct >= FLOOR]


def controls():
    plans = plan_controls()
    rng = random.Random(CONTROL_SEED)
    receipt = []
    for plan in plans:
        arm, target = plan.arm, plan.target
        forms, chart, bodies = plant_bodies(arm, target, rng)
        first, left, second, right = target
        positive = run_arm(bodies, add_raw_header(bodies), FORMS, arm)
        planted = positive.pairs[target]
        sealed = positive.training[first, left]
        assert sealed.cut == plan.cut
        assert sealed.bindings == tuple(sorted((c, chart[c]) for c in set(forms[left][:plan.cut])))
        assert sealed.tail and all(expected == actual for _, _, expected, actual in sealed.tail)
        assert planted.exact and planted.independent_correct >= FLOOR
        assert planted.common == plan.common
        assert tuple(i for i, *_ in planted.predictions) == plan.eligible
        assert all(expected == actual == chart[letter] for _, letter, expected, actual in planted.predictions)
        # Compare with the injected chart, in addition to the inferred-chart replays.
        used = set()
        for panel, form in ((first, left), (second, right)):
            literal = tuple(chart[c] for c in forms[form])
            assert literal == positive.local[panel, form].glyphs
            used.update(literal)
        changed = arm.start + plan.eligible[0]
        replacement = min(set(range(83)) - used - {MARKER})
        mutant = list(bodies[second])
        assert mutant[changed] != replacement
        mutant[changed] = replacement
        assert sum(a != b for a, b in zip(bodies[second], mutant)) == 1
        corrupted = tuple(tuple(mutant) if i == second else body for i, body in enumerate(bodies))
        negative = run_arm(corrupted, add_raw_header(corrupted), FORMS, arm)
        rejected = negative.pairs[target]
        wrong = [p for p in rejected.predictions if p[2] != p[3]]
        assert negative.training[first, left] == sealed
        assert not rejected.exact and len(wrong) == 1 and wrong[0][0] == plan.eligible[0]

        receipt.append({
            **asdict(plan), "arm": arm.name, "injected_chart": chart,
            "planted_tail": sealed.tail, "planted_predictions": planted.predictions,
            "positive_qualified": qualified(positive), "negative_qualified": qualified(negative),
            "mutant_second_local_exact": negative.local[second, right].exact,
            "changed_body_cell": changed, "wrong_prediction": wrong[0],
        })
    return receipt


def adjacent_pairs(forms, arm):
    return [[(i, i + 1, a) for i, (a, b) in enumerate(zip(word, word[1:])) if a == b]
            for word in normalize(forms, arm)]


def shuffle_forms(rng):
    decoys = []
    for word in FORMS:
        positions = [i for i in range(len(STEM), len(word)) if word[i] != " "]
        letters = [word[i] for i in positions]
        rng.shuffle(letters)
        decoy = list(word)
        for i, letter in zip(positions, letters):
            decoy[i] = letter
        text = "".join(decoy)
        assert text.startswith(STEM)
        assert Counter(text) == Counter(word)
        assert [i for i, c in enumerate(text) if c == " "] == [i for i, c in enumerate(word) if c == " "]
        decoys.append(text)
    return tuple(decoys)


def locations(physical, panel, arm, offsets):
    return [
        {"text_index": i, "body_index": arm.start + i, "raw_index": arm.start + i + 1,
         "glyph": physical[panel][arm.start + i + 1][3],
         "eye_coordinates": physical[panel][arm.start + i + 1][4]}
        for i in offsets
    ]


def inspect_arm(bodies, raw, physical, arm):
    check = run_arm(bodies, raw, FORMS, arm)
    forms = normalize(FORMS, arm)
    local = []
    for (panel, form), probe in check.local.items():
        record = {"panel": PANELS[panel], "form": FORM_IDS[form],
                  "length": len(probe.glyphs), "compatible": probe.compatible,
                  "exact": probe.exact, "body_start": arm.start, "raw_start": arm.start + 1}
        if probe.conflict:
            left, right, reason = probe.conflict
            record["conflict"] = {"kind": reason, "letters": [forms[form][i] for i in (left, right)],
                                  "locations": locations(physical, panel, arm, (left, right))}
        local.append(record)
    exact_pairs = [
        {"first_panel": PANELS[first], "first_form": FORM_IDS[left], "first_text": forms[left],
         "second_panel": PANELS[second], "second_form": FORM_IDS[right], "second_text": forms[right],
         "tail": check.training[first, left].tail, **asdict(probe),
         "distinct_correct": probe.independent_correct}
        for (first, left, second, right), probe in check.pairs.items() if probe.exact
    ]
    return {
        "forms": dict(zip(FORM_IDS, forms)),
        "doubles": dict(zip(FORM_IDS, adjacent_pairs(FORMS, arm))),
        "local_exact": sum(probe.exact for probe in check.local.values()),
        "training_legal": sum(train.bindings is not None for train in check.training.values()),
        "final_segment_exact": sum(check.local[key].exact for key in check.training),
        "prefix_histogram": dict(Counter(probe.compatible for probe in check.local.values())),
        "exact_pairs": exact_pairs, "score": check.score, "local": local,
    }


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def protocol_hash():
    note = (ROOT / "notes/work/WORK_W253.md").read_text()
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    return sha256(protocol.encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Start supplied by date -u")
    args = parser.parse_args()
    clock = perf_counter()
    files = ("messages.json", "trigrams.csv")
    script_hashes = {script: file_hash(Path(__file__).with_name(script))
                     for script in ("run.py", "screen.py", "replay.py")}
    protocol = protocol_hash()

    control_receipt = controls()
    controls_done = perf_counter()
    write_json("controls.json", {"seed": CONTROL_SEED, "protocol_sha256": protocol,
                                "script_sha256": script_hashes, "cases": control_receipt})

    raw, bodies = read_direct()
    independent_raw, physical = replay.read_physical()
    assert raw == independent_raw
    assert sum(map(len, bodies)) == 1027
    assert all(body[0] == MARKER for body in bodies)
    eye = {arm.name: inspect_arm(bodies, raw, physical, arm) for arm in ARMS}
    observed = max(row["score"] for row in eye.values())
    rng = random.Random(DECOY_SEED)
    decoy_maxima = []
    decoy_local = decoy_training = decoy_exact = 0
    decoy_local_packets = 0
    for _ in range(DECOYS):
        texts = shuffle_forms(rng)
        slots = [run_arm(bodies, independent_raw, texts, arm) for arm in ARMS]
        decoy_maxima.append(max(slot.score for slot in slots))
        local_matches = sum(probe.exact for slot in slots for probe in slot.local.values())
        decoy_local += local_matches
        decoy_local_packets += bool(local_matches)
        decoy_training += sum(train.bindings is not None for slot in slots for train in slot.training.values())
        decoy_exact += sum(probe.exact for slot in slots for probe in slot.pairs.values())
    upper = 1 + sum(value >= observed for value in decoy_maxima)
    local_count = sum(row["local_exact"] for row in eye.values())
    verdict = "SIGNAL" if observed >= FLOOR and upper / (DECOYS + 1) <= .05 else (
        "UNCLEAR" if local_count else "NOTHING"
    )
    receipt = {
        "started_utc": args.started_utc, "script_sha256": script_hashes, "protocol_sha256": protocol,
        "input_sha256": {name: file_hash(ROOT / "data/derived" / name) for name in files},
        "raw_lengths": dict(zip(PANELS, map(len, raw))),
        "raw_first_cells": dict(zip(PANELS, (panel[:2] for panel in raw))),
        "physical_trigrams": sum(map(len, physical)),
        "body_doubles": {name: sum(a == b for a, b in zip(body, body[1:]))
                         for name, body in zip(PANELS, bodies)},
        "positive_targets": len(control_receipt), "negative_targets": len(control_receipt),
        "control_seconds": controls_done - clock,
        "elapsed_seconds": perf_counter() - clock,
        "arms": eye, "observed_maximum": observed,
        "decoys": {"seed": DECOY_SEED, "replicates": DECOYS, "maxima": decoy_maxima,
                   "local_exact": decoy_local, "packets_with_local_exact": decoy_local_packets,
                   "legal_trainings": decoy_training, "joint_exact": decoy_exact},
        "tail_numerator": upper, "tail_denominator": DECOYS + 1, "verdict": verdict,
    }
    write_json("main.json", receipt)
    print(json.dumps({arm: {k: row[k] for k in ("local_exact", "training_legal", "prefix_histogram", "score")}
                      for arm, row in eye.items()}, sort_keys=True))
    print(f"{verdict}: score={observed}, tail={upper}/{DECOYS + 1}, "
          f"null local={decoy_local}, null joint={decoy_exact}, runtime={receipt['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
