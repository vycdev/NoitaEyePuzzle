"""Score the sealed two-source stress panels and audit anchor conflicts."""

import math
import random
from collections import Counter

from anchors import DOSES, brute_hits, constraints, hit_counts, rejection_slots
from common import HOLD, KNOWN, SIZE, oracle
from physical import historical_endpoint, literal_map


def forecast_counts(forecast, hold):
    correct = sum(value == glyph for value, glyph in zip(forecast, hold))
    emitted = sum(value is not None for value in forecast)
    return correct, emitted - correct


def verify_supply(packet, answer, menu):
    deck = answer["deck"]
    schedule = menu[answer["planted"]]
    for tokens, wire in zip(answer["body_codes"], answer["glyphs"]):
        assert oracle.trace(tokens, deck, schedule)[0] == wire
    fits = [dict(values) for _, values in packet["fits"]]
    implied = {}
    for slot in range(SIZE):
        possibles = set()
        for fit in fits:
            if slot in fit:
                possibles.add(fit[slot])
            else:
                possibles.update(set(range(SIZE)) - set(fit.values()))
            if len(possibles) > 1:
                break
        if len(possibles) == 1:
            implied[slot] = possibles.pop()
    reachable = []
    seen = set(implied)
    for body, tokens in enumerate(answer["body_codes"][:-1]):
        ids, _ = oracle.trace(tokens[:48], range(SIZE), schedule)
        for cell, slot in enumerate(ids[KNOWN:], KNOWN):
            if slot in seen:
                continue
            seen.add(slot)
            reachable.append([slot, answer["glyphs"][body][cell], body, cell])
            assert deck[slot] == reachable[-1][1]
    selection = answer["selection"]
    assert dict(selection["fixed"]) == implied and reachable == selection["reachable"]
    assert packet["chron"] == [row[:2] for row in reachable[:4]]
    pool = sorted(set(range(SIZE)) - set(implied) - {slot for slot, _ in packet["chron"]})
    draw = random.Random(f"W205:{packet['id']}:uniform").sample(pool, min(4, len(pool)))
    assert pool == selection["other"] and packet["uniform"] == [[slot, deck[slot]] for slot in draw]


def check_rejection(bound, deck, expected):
    independent = set()
    ids, values = tuple(bound), tuple(bound.values())
    for slot, glyph in enumerate(deck):
        if literal_map((*ids, slot), (*values, glyph)) is None:
            independent.add(slot)
    assert expected == independent


def scope_counts(record, answer, hold):
    outcome = {}
    true = answer["actual_index"]
    base = record["base"]
    for arm, _, _ in DOSES:
        row = record[arm]
        if row is None:
            outcome[arm] = {"unavailable": 1}
            continue
        for old, new in zip(base["schedules"], row["schedules"]):
            assert set(new) <= set(old)
        kept_true, kept_wrong = row["schedules"][true], row["schedules"][1 - true]
        assert answer["planted"] in kept_true
        joint = row["joint_consensus"]
        missing = row["candidate_consensus"][1 - true]
        good_joint, bad_joint = forecast_counts(joint, hold)
        good_missing, bad_missing = forecast_counts(missing, hold)
        lost = sum(before == glyph and after != glyph
                   for before, after, glyph in zip(base["joint_consensus"], joint, hold))
        assert not lost
        outcome[arm] = {
            "completed": 1, "correct_unique": int(not kept_wrong), "false_unique": int(bool(kept_wrong)),
            "true_witnesses": len(kept_true), "wrong_witnesses": len(kept_wrong),
            "wrong_entries_removed": int(bool(base["schedules"][1 - true]) and not kept_wrong),
            "correct_joint_forecasts": good_joint, "wrong_joint_forecasts": bad_joint,
            "correct_missing_forecasts": good_missing, "wrong_missing_forecasts": bad_missing,
            "lost_correct_joint_forecasts": lost,
            "planted_schedule_wrong": int(answer["planted"] in kept_wrong),
            "other_schedule_rescue": int(bool(kept_wrong) and answer["planted"] not in kept_wrong),
        }
    return outcome


def explain_window(packet, answer, menu, horizon, record, audit_subsets):
    true = answer["actual_index"]
    wire = dict(packet["targets"])[horizon]
    fits = {index: dict(values) for index, values in packet["fits"]}
    target_sets = {index: bound for index, candidate, bound, _ in constraints(packet["candidates"], wire, fits, menu)
                   if candidate != true}
    deck = answer["deck"]
    masks = {index: rejection_slots(bound, deck) for index, bound in target_sets.items()}
    assert set(masks) == set(record["base"]["schedules"][1 - true])
    for index, mask in masks.items():
        check_rejection(target_sets[index], deck, mask)
    last = record["chron4"]
    selection = answer["selection"]
    reachable = {row[0] for row in selection["reachable"]}
    available = selection["other"]
    all_masks = list(masks.values())
    counts = hit_counts(all_masks, available)
    denominators = [math.comb(len(available), d) for d in range(5)]
    if audit_subsets:
        assert counts == [brute_hits(all_masks, available, d) for d in range(5)]
    reachable_hits = hit_counts(all_masks, reachable)
    reachable_minimum = next((i for i, count in enumerate(reachable_hits) if count), None)
    first_hit = {}
    for arm, kind, n in DOSES:
        row = record[arm]
        if row is None:
            continue
        chosen = packet[kind][:n] if kind else []
        lost = {idx: next((slot for slot, _ in chosen if slot in mask), None) for idx, mask in masks.items()}
        assert {index for index, slot in lost.items() if slot is None} == set(row["schedules"][1 - true])
        first_hit[arm] = [[idx, slot] for idx, slot in lost.items() if slot is not None]
    return {
        "fixed_slots": len(selection["fixed"]), "reachable_slots": selection["reachable"],
        "chronological": packet["chron"], "uniform": packet["uniform"],
        "reachable_minimum": reachable_minimum, "every_witness_reachable": all(mask & reachable for mask in all_masks),
        "uniform_numerators": counts, "uniform_denominators": denominators,
        "masks": [[menu[index], sorted(mask)] for index, mask in masks.items()],
        "first_hit": first_hit, "lost_opportunity": last is not None and
        reachable_minimum is not None and bool(last["schedules"][1 - true]),
    }


def score_packet(packet, report, answer, design, menu, budget):
    verify_supply(packet, answer, menu)
    result = {"id": packet["id"], "case": answer["case"], "windows": {}}
    historical = packet["id"].startswith("history:")
    for horizon, _ in packet["targets"]:
        budget.check()
        hold = answer["glyphs"][-1][horizon:horizon + HOLD]
        outcomes = scope_counts(report[str(horizon)], answer, hold)
        explanation = explain_window(packet, answer, menu, horizon, report[str(horizon)], historical)
        result["windows"][str(horizon)] = {"scope": outcomes, "mechanism": explanation}
        if historical:
            result["windows"][str(horizon)]["actual_next_eight"] = hold
            result["windows"][str(horizon)]["forecasts"] = {
                arm: {"joint": row["joint_consensus"], "missing": row["candidate_consensus"][1 - answer["actual_index"]]}
                for arm, row in report[str(horizon)].items() if row is not None
            }
    if historical:
        wrong = packet["candidates"][1 - answer["actual_index"]]
        result["physical_endpoints"] = [
            historical_endpoint(packet["cribs"], packet["calibration"], wrong, answer["glyphs"][-1],
                                old["schedule"], old["compatible_target_prefix"])
            for old in design["historical_endpoints"]
        ]
    return result


def aggregate(records, designs):
    summaries = {str(case["index"]): {"windows": {}, "target": case["sites"], "horizon": case["horizon"]}
                 for case in designs}
    for row in records:
        summary = summaries[str(row["case"])]
        for horizon, window in row["windows"].items():
            groups = summary["windows"].setdefault(horizon, {"arms": {}, "mechanism": Counter()})
            for arm, values in window["scope"].items():
                groups["arms"].setdefault(arm, Counter()).update(values)
            evidence = window["mechanism"]
            minimum = evidence["reachable_minimum"]
            summary_counts = groups["mechanism"]
            summary_counts["draws"] += 1
            summary_counts["min_" + str(minimum)] += 1
            summary_counts["no_reachable_witness_cut"] += not evidence["every_witness_reachable"]
            summary_counts["skipped_reachable_cut"] += evidence["lost_opportunity"]
            for dose in (2, 4):
                denominator = evidence["uniform_denominators"][dose]
                if denominator:
                    summary_counts[f"uniform{dose}_expectation"] += evidence["uniform_numerators"][dose] / denominator
    return summaries
