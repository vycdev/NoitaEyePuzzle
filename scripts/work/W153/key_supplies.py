"""Audit hypothetical selector, reset and chart supplies on the exposed repair menus."""

import argparse
from itertools import combinations
from time import perf_counter

from full_disclosure import RECEIPT as FULL_RECEIPT
from screen import ANSWERS, AUDIT, RESULTS, Problem, cpu_seconds, digest, dump, load
from sensitivity import RECOUNT, SENSITIVITY, STRESS, check_cpu, remaining_cpu
from run import check_witness


FACTS = ("selectors", "relative_reset", "chart")


def gauge(truth, opening, q):
    a, b = [truth["chart"][name] for name in opening[:2]]
    scale = pow((b - a) % q, -1, q)
    return {
        "selectors": [(scale * r) % q for r in truth["selectors"]],
        "relative_reset": (scale * (truth["resets"][1] - truth["resets"][0])) % q,
        "chart": [(scale * (position - a)) % q for position in truth["chart"]],
    }


def facts_in_witness(entry, actions, fit, actual):
    q, (left, right) = entry["q"], entry["windows"]
    candidate = {**entry, "windows": [left, {**right, "actions": actions}]}
    model = Problem(candidate, (0, 1))
    witnesses = list(model.census())
    assert len(witnesses) == 1
    witness = witnesses[0]
    check_witness(candidate, (0, 1), witness)
    selectors = fit["selectors"]
    left_reset = (-selectors[left["actions"][0]]) % q
    right_reset = fit["right_reset"]
    assert witness["selectors_and_resets"] == [*selectors, left_reset, right_reset]
    return {
        "selectors": selectors == actual["selectors"],
        "relative_reset": (right_reset - left_reset) % q == actual["relative_reset"],
        "chart": all(actual["chart"][label] == position for label, position in witness["partial_chart"]),
    }


def run():
    earlier = [RECOUNT, SENSITIVITY, *(RESULTS / f"{name}.json" for name in (
        "allocation", "full_disclosure", "commuting", "reset_compensation", "anchor_controls", "trusted",
    ))]
    budget = remaining_cpu(load(AUDIT), *earlier)
    start_cpu, start_wall = cpu_seconds(), perf_counter()
    sensitivity = load(SENSITIVITY)
    assert digest(STRESS) == sensitivity["bulk"]["sha256"]
    exposed, answers = load(STRESS), load(ANSWERS)
    full = load(FULL_RECEIPT)["rows"]["32"]
    supplies = [group for count in range(4) for group in combinations(FACTS, count)]
    rows = {setting: {} for setting in ("20/26", "20/32", "32/32")}
    certificates = 0
    for name, row in exposed.items():
        if row["entry"]["q"] != 83:
            continue
        left, right = row["entry"]["windows"]
        truth = answers[name]
        actual = gauge(truth, left["seen"], 83)
        expected = right["actions"]
        full_right = {"".join(map(str, expected))}
        for variant in full[name]["surviving_alternatives"]:
            altered = list(expected)
            for t, old, new in variant["edits"]:
                assert altered[t] == old
                altered[t] = new
            full_right.add("".join(map(str, altered)))
        for setting, (l, r) in zip(rows, ((20, 26), (20, 32), (32, 32))):
            entry = {**row["entry"], "windows": [
                {**left, "seen": truth["emissions"][0][:l]}, {**right, "seen": right["seen"][:r]},
            ]}
            choices = []
            for text, fit in row["fits"].items():
                if fit["counts"][r - 20] == 0 or (l == 32 and text not in full_right):
                    continue
                assert fit["counts"][r - 20] == 1
                actions = list(map(int, text))
                distance = sum(a != b for a, b in zip(actions, expected))
                facts = facts_in_witness(entry, actions, fit, actual)
                certificates += 1
                if distance:
                    choices.append((distance, facts))
                else:
                    assert all(facts.values())
            rows[setting][name] = {
                "+".join(group) or "none": sorted(distance for distance, facts in choices
                                                  if all(facts[fact] for fact in group))
                for group in supplies
            }
        check_cpu(start_cpu, budget)
    summary = {}
    for setting, cases in rows.items():
        summary[setting] = {}
        for group in supplies:
            label = "+".join(group) or "none"
            sets = [case[label] for case in cases.values()]
            summary[setting][label] = {
                "wrong_radius_five": sum(len(values) for values in sets),
                "all_two_robust": sum(not any(distance <= 4 for distance in values) for values in sets),
                "all_three_excluded": sum(not values for values in sets),
            }
    dump(RESULTS / "key_supplies.json", {
        "summary": summary, "cases": rows, "certificates": certificates,
        "cpu_seconds": check_cpu(start_cpu, budget), "wall_seconds": perf_counter() - start_wall,
    })


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
