"""Rephase ordinary banks in otherwise matched hold-out bodies."""

import argparse
import random
import time
from collections import Counter

from common import GENERATED, NOTE, RESULTS, WIDTHS, density_target, digest, dump, load, utc
from continuity import bank_prefix, forward_continuity, holdout_indices, literal_bank, replay_chart, reverse_continuity
from infer import Budget, Capped

ARMS = ("shared_rotation", "independent_rotation", "rephased_drift")
POLICIES = ("shared_start", "free_start")


def draw_phases(rng):
    return {char: rng.randrange(width) for char, width in WIDTHS.items()}


def rotate_chart(chart, offsets):
    return {glyph: bank[(i + offsets[char]) % len(bank)]
            for char, bank in chart.items() for i, glyph in enumerate(bank)}


def prepare():
    start = utc()
    began = time.process_time()
    input_truth = load(GENERATED / "dense_answers.json")
    pairs = {packet["pair"]: packet for packet in input_truth["pairs"]}
    positions = {pair: ident for ident, (pair, arm) in input_truth["ids"].items() if arm == "insertion"}
    phase_rng = random.Random(168901)
    order_rng = random.Random(168902)
    choices = {}
    for pair in sorted(positions):
        shared = draw_phases(phase_rng)
        individual = [draw_phases(phase_rng) for _ in range(4)]
        choices[pair] = {"shared_rotation": [shared] * 4, "independent_rotation": individual,
                         "rephased_drift": individual}
    records, truth = [], {}
    query = [(pair, arm) for pair in positions for arm in ARMS]
    order_rng.shuffle(query)
    for index, (pair, arm) in enumerate(query):
        ident = f"phase-{index:03d}"
        packet = pairs[pair]
        if arm == "rephased_drift":
            drift = {pair[i]: pair[1 - i] for pair in packet["swaps"] for i in range(2)}
        else:
            drift = {}
        output = []
        for body, offsets in zip(packet["bodies"][4:], choices[pair][arm]):
            action = rotate_chart(packet["chart"], offsets)
            phase_rotated = [action.get(glyph, glyph) for glyph in body["glyphs"]["insertion"]]
            output.append([drift.get(glyph, glyph) for glyph in phase_rotated])
        records.append({"id": ident, "training_id": positions[pair], "bodies": output})
        truth[ident] = [pair, arm, positions[pair]]
    meta = {"start": start, "end": utc(), "seed": 168901, "protocol": digest(NOTE),
            "cpu_seconds": time.process_time() - began}
    dump(GENERATED / "phase_holdout.json", {"packets": records, **meta})
    dump(GENERATED / "phase_answers.json", {"ids": truth, "offsets": choices, **meta})


def test():
    start = utc()
    began = time.process_time()
    cohort_path = GENERATED / "phase_holdout.json"
    baseline_path = GENERATED / "dense_sealed.json"
    fit_paths = [GENERATED / f"dense_fit_{method}.json" for method in ("forward", "reverse")]
    fit_left, fit_right = [load(path)["fits"] for path in fit_paths]
    training = {row["id"]: row["cribs"] for row in load(GENERATED / "dense_training.json")["packets"]}
    base = load(baseline_path)["rows"]
    phase_cpu = [0.0, 0.0]
    records = {}
    for record in load(cohort_path)["packets"]:
        ident, training_id, tapes = record["id"], record["training_id"], record["bodies"]
        left, right = fit_left[training_id], fit_right[training_id]
        fit = base[training_id]
        if fit["status"] != "complete":
            records[ident] = {"status": "training UNKNOWN"}
            continue
        selected = set(fit["forced"])
        lengths = [len(tape) for tape in tapes]
        hits = sum(glyph in selected for tape in tapes for glyph in tape)
        density = hits / sum(lengths)
        base_pass = len(selected) >= 16 and abs(density - density_target(lengths)) <= .04 and (
            fit["min_context_errors"] > fit["marker_error_limit"]
        )
        rules = {}
        for policy in POLICIES:
            states = []
            for method, (algorithm, paths) in enumerate(
                [(forward_continuity, left["paths"]), (reverse_continuity, right["paths"])]
            ):
                check_start = time.process_time()
                budget = Budget(6, check_start + (50 - phase_cpu[method]))
                try:
                    budget.check()
                    outcome = algorithm(paths, tapes, budget, free_start=policy == "free_start")
                    budget.check()
                    if outcome["possible"]:
                        replay_chart(outcome["chart"], outcome["drops"], training[training_id], tapes,
                                     free_start=policy == "free_start")
                    states.append(outcome["possible"])
                except Capped:
                    states.append(None)
                phase_cpu[method] += time.process_time() - check_start
            if None in states:
                rules[policy] = {"status": "UNKNOWN"}
            else:
                assert states[0] == states[1]
                rules[policy] = {"status": "complete", "chart": states[0], "qualified": base_pass and states[0]}
        records[ident] = {"status": "complete", "rules": rules, "density": density}
    dump(GENERATED / "phase_sealed.json", {
        "start": start, "end": utc(), "baseline": digest(baseline_path), "holdout": digest(cohort_path),
        "fits": [digest(path) for path in fit_paths], "rows": records,
        "cpu_seconds": time.process_time() - began, "method_seconds": phase_cpu,
    })


def grade():
    start = utc()
    began = time.process_time()
    cohort_path = GENERATED / "phase_holdout.json"
    answer_path = GENERATED / "phase_answers.json"
    seal_path = GENERATED / "phase_sealed.json"
    sealed = load(seal_path)
    assert sealed["holdout"] == digest(cohort_path)
    revealed = utc()
    assert revealed >= sealed["end"]
    answers = load(answer_path)
    packets = {packet["pair"]: packet for packet in load(GENERATED / "dense_answers.json")["pairs"]}
    holdouts = {packet["id"]: packet["bodies"] for packet in load(cohort_path)["packets"]}
    summary = {arm: {policy: Counter() for policy in POLICIES} for arm in ARMS}
    rows = {arm: [] for arm in ARMS}
    checks = Counter()
    for ident, (pair, arm, _) in answers["ids"].items():
        packet = packets[pair]
        phase_by_body = answers["offsets"][str(pair)][arm]
        reserve = set(packet["reserve"])
        swap = {pair[i]: pair[1 - i] for pair in packet["swaps"] for i in range(2)} if arm == "rephased_drift" else {}
        for body, tape, offsets in zip(packet["bodies"][4:], holdouts[ident], phase_by_body):
            marks = dict(body["markers"]["insertion"])
            runs = Counter(offsets)
            original = []
            for i, char in enumerate(body["text"]):
                bank = packet["chart"][char]
                original.append(bank[runs[char] % len(bank)])
                runs[char] += 1
                if i in marks:
                    original.append(marks[i])
            assert [swap.get(glyph, glyph) for glyph in original] == tape
            inverse = [swap.get(glyph, glyph) for glyph in tape]
            assert [index for index, glyph in enumerate(inverse) if glyph not in reserve] == body["positions"]["insertion"]
            assert all(left != right for left, right in zip(tape, tape[1:]))
            assert all(literal_bank(bank, [inverse], True) for bank in packet["chart"].values())
            checks["body_replays"] += 1
            checks["tokens"] += len(tape)
        item = sealed["rows"][ident]
        rows[arm].append({"pair": pair, "id": ident, **item})
        for policy, record in item.get("rules", {}).items():
            summary[arm][policy][record["status"]] += 1
            if record["status"] == "complete":
                if arm == "shared_rotation" or (arm == "independent_rotation" and policy == "free_start"):
                    assert record["chart"]
                summary[arm][policy]["chart_yes"] += record["chart"]
                summary[arm][policy]["qualified"] += record["qualified"]
        checks["classification_replays"] += 1
    dump(RESULTS / "phase.json", {
        "start": start, "end": utc(), "answer_reveal": revealed, "seal_time": sealed["end"],
        "seal": digest(seal_path), "answers": digest(answer_path), "checks": dict(checks), "summary": summary,
        "rows": rows, "protocol": answers["protocol"],
        "cpu_seconds": {"generate": answers["cpu_seconds"], "test": sealed["cpu_seconds"],
                        "grade": time.process_time() - began},
    })
    print(summary)


def tiny():
    start = utc()
    began = time.process_time()
    rng = random.Random(168903)
    counts = Counter()
    for width in (2, 3):
        bank = tuple(range(width))
        labels = tuple(range(width + 2))
        for _ in range(512):
            bodies = []
            for _ in range(3):
                phase = rng.randrange(width)
                filtered = [bank[(index + phase) % width] for index in range(rng.randrange(12))]
                if filtered and rng.random() < .4:
                    filtered[rng.randrange(len(filtered))] = rng.randrange(width)
                tapes = [[glyph] + rng.choices(labels[width:], k=rng.randrange(2)) for glyph in filtered]
                bodies.append([glyph for group in tapes for glyph in group])
            known = holdout_indices(bodies, labels)
            brute = all(any(literal_bank(bank[offset:] + bank[:offset], [body]) for offset in range(width))
                        for body in bodies)
            assert bank_prefix(bank, known, True) == literal_bank(bank, bodies, True) == brute
            counts["cases"] += 1
            counts["feasible"] += brute
    out = {"start": start, "end": utc(), "cpu_seconds": time.process_time() - began, **counts}
    dump(GENERATED / "phase_tiny.json", out)
    print(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("tiny", "prepare", "test", "grade"))
    globals()[cli.parse_args().stage]()
