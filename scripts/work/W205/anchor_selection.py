"""Compare target-independent choices of four original-slot bindings."""

import argparse
import hashlib
import math
from collections import Counter
from pathlib import Path

from anchors import constraints, extend, forced, hit_counts, rejection_slots, solve_window
from common import KNOWN, SIZE, Budget, checked_load, file_pin, load, oracle, save, verified_menu
from evaluate import forecast_counts
from physical import collapse, literal_map, literal_witness
from study import BULK, NOTE, RESULTS, pins, time_fields


VARIANTS = ("round4", "minimax4", "rare4")
CAPS = {"export": 45, "solve": 115, "replay": 195, "score": 246}


def counterfactual_score(slot, active):
    remaining = [0] * SIZE
    for bound in active.values():
        options = [bound[slot]] if slot in bound else set(range(SIZE)) - set(bound.values())
        for glyph in options:
            remaining[glyph] += 1
    return max(remaining), sum(n * n for n in remaining)


def selection(fits, evidence):
    chronological = {}
    frequency = Counter()
    for body, cell, slot, glyph in evidence:
        chronological.setdefault(slot, glyph)
        frequency[slot] += 1
    round_order = dict((slot, glyph) for _, _, slot, glyph in sorted(evidence, key=lambda x: (x[1], x[0])))
    rare_order = sorted(chronological, key=lambda slot: frequency[slot])
    active = dict(fits)
    remaining = dict(chronological)
    learned = []
    for _ in range(min(4, len(remaining))):
        fixed = forced(active)
        informative = [slot for slot in remaining if slot not in fixed]
        slot = min(informative, key=lambda s: counterfactual_score(s, active)) if informative else next(iter(remaining))
        pair = [slot, remaining.pop(slot)]
        learned.append(pair)
        active = {index: joined for index, bound in active.items()
                  for joined in [extend(bound, [pair])] if joined is not None}
        assert active
    return {
        "round4": [[slot, glyph] for slot, glyph in list(round_order.items())[:4]],
        "minimax4": learned,
        "rare4": [[slot, chronological[slot]] for slot in rare_order[:4]],
    }


def load_inputs(kind):
    prepared = load(BULK / f"{kind}-prepare.json")
    solved = load(BULK / f"{kind}-solve.json")
    audit = load(BULK / f"{kind}-replay.json")
    assert solved["prepare"] == file_pin(BULK / f"{kind}-prepare.json")
    assert audit["solve"] == file_pin(BULK / f"{kind}-solve.json")
    packets = checked_load(BULK / f"{kind}-packets.json.gz", prepared["packets"])
    return prepared, solved, set(audit["audited"]), {p["id"]: p for p in packets}


def freeze(utc):
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("### Follow-up 4", 1)[1].split("\n## Results\n", 1)[0]
    save(BULK / "selectors-freeze.json", {
        "utc": utc, "protocol": hashlib.sha256(fixed.encode()).hexdigest(),
        "dependencies": pins(), "program": file_pin(Path(__file__)), "caps": CAPS,
    })


def write(stage, utc, previous, rows, budget):
    path = BULK / f"selectors-{stage}-rows.json.gz"
    save(path, rows)
    save(BULK / f"selectors-{stage}.json", {
        "utc": utc, "input": file_pin(BULK / f"selectors-{previous}.json"),
        "rows": file_pin(path), "completed": len(rows), **time_fields(budget),
    })
    print(f"Selectors {stage}: {len(rows)} packets, {budget.elapsed:.2f} CPU seconds", flush=True)


def stage_input(stage, previous):
    receipt = load(BULK / f"selectors-{previous}.json")
    budget = Budget(used=receipt["used_cpu_seconds"], limit=CAPS[stage])
    rows = checked_load(BULK / f"selectors-{previous}-rows.json.gz", receipt["rows"])
    return rows, budget


def export(utc):
    budget = Budget(limit=CAPS["export"])
    frozen = load(BULK / "selectors-freeze.json")
    assert frozen["program"] == file_pin(Path(__file__)) and frozen["dependencies"] == pins()
    menu = verified_menu("FI30")
    rows = {}
    for kind in ("history", "transfer"):
        prepared, _, audited, packets = load_inputs(kind)
        answers = checked_load(BULK / f"{kind}-reveal.json.gz", prepared["reveal"])["answers"]
        for answer in answers:
            try:
                budget.check()
            except TimeoutError:
                break
            packet_id = answer["id"]
            if packet_id not in audited:
                continue
            fixed = dict(answer["selection"]["fixed"])
            schedule = menu[answer["planted"]]
            observed = []
            for body, tokens in enumerate(answer["body_codes"][:-1]):
                ids = oracle.trace(tokens[:48], range(SIZE), schedule)[0]
                for cell, slot in enumerate(ids[KNOWN:], KNOWN):
                    if slot not in fixed:
                        glyph = answer["glyphs"][body][cell]
                        assert glyph == answer["deck"][slot]
                        observed.append([body, cell, slot, glyph])
            rows[packet_id] = {"fits": packets[packet_id]["fits"], "observed": observed}
    write("export", utc, "freeze", rows, budget)


def solve(utc):
    exported, budget = stage_input("solve", "export")
    menu = verified_menu("FI30")
    choices = {}
    for packet_id, evidence in exported.items():
        try:
            budget.check()
            choices[packet_id] = selection({idx: dict(v) for idx, v in evidence["fits"]}, evidence["observed"])
        except TimeoutError:
            break
    plan = BULK / "selectors-plans.sealed.json.gz"
    save(plan, choices)
    rows = {}
    for kind in ("history", "transfer"):
        _, _, _, packets = load_inputs(kind)
        for packet_id, packet in packets.items():
            if packet_id not in choices:
                continue
            try:
                budget.check()
                horizon, wire = packet["targets"][-1]
                fits = {idx: dict(v) for idx, v in packet["fits"]}
                seals = {}
                for label, supplied in choices[packet_id].items():
                    outcome = solve_window(packet["candidates"], [(horizon, wire)], fits, menu,
                                           {"chron": supplied, "uniform": []}, budget)
                    seals[label] = outcome[str(horizon)]["chron4"]
                rows[packet_id] = {"choices": choices[packet_id], "seals": seals, "plan": file_pin(plan)}
            except TimeoutError:
                break
    write("solve", utc, "export", rows, budget)


def reenact(packet, seals, arm_choices, menu, budget):
    cribs, calibration = packet["cribs"], packet["calibration"]
    horizon, wire = packet["targets"][-1]
    counts = Counter()
    port = []
    for index, _ in packet["fits"]:
        budget.check()
        conflict, named = oracle.scan(cribs, calibration, menu[index], SIZE)
        assert conflict is None
        for label, tokens in enumerate(packet["candidates"]):
            ids = oracle.trace(tokens[:horizon + 8], range(SIZE), menu[index])[0]
            pairs = [*zip(ids[:horizon], wire), *(row[:2] for row in named)]
            port.append((index, label, tokens, ids, pairs))
    for arm, chosen in arm_choices.items():
        if len(chosen) != 4:
            assert seals[arm] is None
            continue
        schedules, forecasts = [[], []], [[], []]
        for index, label, tokens, ids, pairs in port:
            ids_and_glyphs = zip(*[*pairs, *chosen])
            named = literal_map(*ids_and_glyphs)
            if named is None:
                continue
            schedules[label].append(index)
            forecasts[label].append(literal_witness(
                cribs, calibration, tokens, wire, menu[index], ids, named, counts,
            ))
        assert seals[arm] == {
            "schedules": schedules,
            "candidate_consensus": [collapse(rows) for rows in forecasts],
            "joint_consensus": collapse([*forecasts[0], *forecasts[1]]),
        }
    return dict(counts)


def replay(utc):
    solved, budget = stage_input("replay", "solve")
    menu = verified_menu("FI30")
    planned = BULK / "selectors-plans.sealed.json.gz"
    planned_pin = file_pin(planned)
    output = {}
    for kind in ("history", "transfer"):
        _, _, _, packets = load_inputs(kind)
        for packet_id, packet in packets.items():
            if packet_id not in solved:
                continue
            try:
                budget.check()
                row = solved[packet_id]
                assert row["plan"] == planned_pin
                output[packet_id] = reenact(packet, row["seals"], row["choices"], menu, budget)
            except TimeoutError:
                break
    write("replay", utc, "solve", output, budget)


def compare(alternative, old, true, hold):
    wrong = 1 - true
    correct, erroneous = forecast_counts(alternative["candidate_consensus"][wrong], hold)
    good_joint, bad_joint = forecast_counts(alternative["joint_consensus"], hold)
    _, old_errors = forecast_counts(old["candidate_consensus"][wrong], hold)
    unique = not alternative["schedules"][wrong]
    baseline_unique = not old["schedules"][wrong]
    return {
        "matched": 1, "correct_unique": int(unique), "chron_correct_unique": int(baseline_unique),
        "gained_correct_unique": int(unique and not baseline_unique),
        "lost_correct_unique": int(baseline_unique and not unique),
        "correct_missing_forecasts": correct, "wrong_missing_forecasts": erroneous,
        "chron_wrong_missing_forecasts": old_errors,
        "correct_joint_forecasts": good_joint, "wrong_joint_forecasts": bad_joint,
    }


def score(utc):
    replayed, budget = stage_input("score", "replay")
    solved = checked_load(BULK / "selectors-solve-rows.json.gz", load(BULK / "selectors-solve.json")["rows"])
    menu = verified_menu("FI30")
    totals, scored = {}, {}
    for kind in ("history", "transfer"):
        prepared, baseline, _, packets = load_inputs(kind)
        legacy = checked_load(BULK / f"{kind}-sealed.json.gz", baseline["seal"])
        answers = checked_load(BULK / f"{kind}-reveal.json.gz", prepared["reveal"])["answers"]
        arms = {arm: Counter() for arm in (*VARIANTS, "uniform4")}
        totals[kind] = {"arms": arms, "uniform_forecast": Counter(), "physical_replay": Counter(),
                        "planned": len(answers)}
        for answer in answers:
            answer_id = answer["id"]
            if answer_id not in replayed:
                continue
            try:
                budget.check()
                packet = packets[answer_id]
                true = answer["actual_index"]
                horizon, wire = packet["targets"][-1]
                hold = answer["glyphs"][-1][horizon:horizon + 8]
                anchor_variants = solved[answer_id]
                old = legacy[answer_id][str(horizon)]
                all_arms = {**anchor_variants["seals"], "uniform4": old["uniform4"]}
                for arm, row in all_arms.items():
                    if row is not None and old["chron4"] is not None:
                        assert answer["planted"] in row["schedules"][true]
                        arms[arm].update(compare(row, old["chron4"], true, hold))
                fits = {idx: dict(v) for idx, v in packet["fits"]}
                masks = [rejection_slots(bound, answer["deck"])
                         for _, entry, bound, _ in constraints(packet["candidates"], wire, fits, menu)
                         if entry != true]
                all_free = set(range(SIZE)) - {s for s, _ in answer["selection"]["fixed"]}
                other = answer["selection"]["other"]
                if len(other) >= 4:
                    u = totals[kind]["uniform_forecast"]
                    u["paired_masks"] += 1
                    u["full_unforced_expected_rejections"] += hit_counts(masks, all_free)[4] / math.comb(len(all_free), 4)
                    u["outside_chron_expected_rejections"] += hit_counts(masks, other)[4] / math.comb(len(other), 4)
                totals[kind]["physical_replay"].update(replayed[answer_id])
                scored[answer_id] = anchor_variants
            except TimeoutError:
                break
    score_path = BULK / "selectors-scored.json.gz"
    save(score_path, scored)
    save(RESULTS / "selectors.json", {
        "utc": utc, "timings": {stage: load(BULK / f"selectors-{stage}.json")
                                for stage in ("export", "solve", "replay")},
        "freeze": load(BULK / "selectors-freeze.json"),
        "result": file_pin(score_path), "scored": len(scored), "totals": totals,
        "unknown_audited": sorted(set(replayed) - set(scored)), **time_fields(budget),
    })
    print(f"Selectors scored {len(scored)} packets, {budget.used + budget.elapsed:.2f} cumulative CPU seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "export", "solve", "replay", "score"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    globals()[args.stage](args.utc)
