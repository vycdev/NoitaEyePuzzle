"""Find smaller-support legal witnesses for fixed in-bucket overhangs."""

import argparse
import math
import random
from collections import Counter
from fractions import Fraction
from functools import lru_cache

import boundary_screen as sc
from audit import literal_source, mask_contains, mismatch_counts
from frontier import CERTIFICATES
from joint import complete_chart
from source_bank import State, coordinate_problem, starting_digits
from witness_weight import counts_by_partition, log_ratio, source_weight
from witnesses import rows_from_jsonl

INPUT = sc.WORK / "prior_challenges.json"
GRADE = sc.WORK / "prior_grade.json"
SOLVED = sc.WORK / "prior_solved.jsonl"
REPORT = sc.RESULTS / "support_search.json"
TEMPERATURES = [0.95 * (0.04 / 0.95) ** (step / 99) for step in range(100)]


def prepare():
    truths = sc.read(sc.TRUTH)["packets"]
    indexed = {record["id"]: record for record in truths}
    missing = {record["seed"]: record["absent"] for record in truths if record["arm"] == "one"}
    public, grades = [], []
    for record in sc.read(CERTIFICATES)["records"]:
        if record["arm"] != 0 or record["status"] != "witness":
            continue
        challenge = record["case"]
        packet_id = challenge["id"]
        plant = indexed[packet_id]
        rows, periods = challenge["rows"], challenge["periods"]
        source = literal_source(rows, periods, plant["chart"])
        planted = record["truth_windows"]
        absent = missing[plant["seed"]]
        raw, rate, _ = source_weight(source, planted, absent)
        target = raw * rate
        public.append({**challenge, "initial_chart": record["chart"], "matched_leg": absent,
                       "target": [str(target.numerator), str(target.denominator)]})
        grades.append({"id": packet_id, "truth_windows": planted, "chart": plant["chart"]})
    sc.write(INPUT, public)
    sc.write(GRADE, {"pin": sc.digest(INPUT), "grading": grades})
    return {"cases": len(public)}


@lru_cache(maxsize=None)
def acceptance(width, pairs):
    counts = counts_by_partition(27, width)
    p = Fraction(counts[pairs] - 1, 27 ** width)
    return 1 - (1 - p) ** 64


def prior_by_support(windows):
    free = 78 - sum(window[2] for window in windows)
    denominator = math.comb(125, 27) * 27 ** free
    return tuple(Fraction(math.comb(125 - used, 27 - used), denominator) for used in range(28))


def state_weight(state, a, width, prior):
    positions = state.codes[state.out_count + a:state.out_count + a + width]
    pairs = sum(math.comb(frequency, 2) for frequency in Counter(positions).values())
    return prior[state.unique[1]] * acceptance(width, pairs)


def maximum_support(prior, target):
    return max((k for k, weight in enumerate(prior) if weight >= target), default=-1)


def sampled_change(state, sources, rng, kind):
    if kind == 0:
        slot = rng.randrange(len(state.colors))
        return {slot: (state.colors[slot] + rng.randrange(1, 5)) % 5}
    if kind == 1:
        left, right = (rng.randrange(len(state.colors)) for _ in range(2))
        return {left: state.colors[right], right: state.colors[left]}
    left, right = (rng.choice(sources) for _ in range(2))
    changes = {}
    for a, b in zip(left, right):
        color = state.colors[b]
        if changes.setdefault(a, color) != color:
            return {}
    return changes


def optimize(case):
    rows = tuple(map(tuple, case["rows"]))
    periods = tuple(case["periods"])
    windows = case["windows"]
    packet_id = case["id"]
    used, out, sources = coordinate_problem(rows, periods, windows, 0, (1, 2))
    chart = tuple(map(tuple, case["initial_chart"]))
    initial = starting_digits(used, out, chart)
    best_support = State(out, sources, initial).unique[1]
    least_support_colors = initial.copy()
    best_prior_colors = initial.copy()
    target = Fraction(*map(int, case["target"]))
    a, _, width = windows[case["matched_leg"] - 1]
    prior = prior_by_support(windows)
    threshold = maximum_support(prior, target)
    best_weight = state_weight(State(out, sources, initial), a, width, prior)
    initial_weight = best_weight
    competitive_support = maximum_support(prior, best_weight)
    assert best_weight < target
    rng = random.Random(202612031840000 + packet_id)
    proposals, legal_moves, audits = 0, 0, 0

    def result(state, qualified):
        state.audit()
        assert state.unique[0] == len(out)
        final_chart = complete_chart(used, [tuple(best_prior_colors[pos] for pos in term) for term in out])
        return {"id": packet_id, "hit": qualified, "support_target_bound": threshold,
                "least_support": best_support, "chart": final_chart,
                "initial_log10_ratio": log_ratio(initial_weight / target),
                "best_log10_ratio": log_ratio(best_weight / target),
                "proposals": proposals, "accepted_legal_moves": legal_moves, "objective_audits": audits + 1}

    for restart in range(4):
        colors = initial if restart % 2 == 0 else least_support_colors
        state = State(out, sources, colors)
        state.audit()
        audits += 1
        for temperature in TEMPERATURES:
            for _ in range(2000):
                changes = sampled_change(state, sources, rng, proposals % 5)
                proposals += 1
                undo = {slot: state.colors[slot] for slot, digit in changes.items() if state.colors[slot] != digit}
                if undo:
                    old = state.unique[1]
                    for slot in undo:
                        state.set_digit(slot, changes[slot])
                    support = state.unique[1]
                    if state.unique[0] == len(out) and (
                            support <= old or rng.random() < math.exp((old - support) / temperature)):
                        legal_moves += 1
                        if support < best_support:
                            best_support = support
                            least_support_colors = state.colors[:]
                        if support <= competitive_support:
                            weight = state_weight(state, a, width, prior)
                            if weight > best_weight:
                                best_weight = weight
                                best_prior_colors = state.colors[:]
                                competitive_support = maximum_support(prior, best_weight)
                            if support <= threshold and weight >= target:
                                return result(state, True)
                    else:
                        for slot, digit in undo.items():
                            state.set_digit(slot, digit)
                if proposals % 20000 == 0:
                    state.audit()
                    assert state.unique[0] == len(out)
                    audits += 1
    return result(state, False)


def solve():
    cases = sc.read(INPUT)
    pin = sc.digest(INPUT)
    existing = rows_from_jsonl(SOLVED)
    assert len(existing) <= len(cases)
    assert all(r["pin"] == pin and r["id"] == c["id"] for r, c in zip(existing, cases))
    for case in cases[len(existing):]:
        sc.append(SOLVED, {"pin": pin, **optimize(case)})
    return {"cases": len(cases), "new": len(cases) - len(existing)}


def verify():
    public = sc.read(INPUT)
    grades = sc.read(GRADE)
    pin = sc.digest(INPUT)
    assert grades["pin"] == pin and len(public) == len(grades["grading"])
    solved = rows_from_jsonl(SOLVED)
    records = []
    for i, (case, expected) in enumerate(zip(public, grades["grading"])):
        assert case["id"] == expected["id"]
        rows, periods, windows = case["rows"], case["periods"], case["windows"]
        assert all(w[2] <= 18 and mask_contains(w, "hinted") for w in windows)
        plant = literal_source(rows, periods, expected["chart"])
        assert any(mismatch_counts(plant, windows))
        assert not any(mismatch_counts(plant, expected["truth_windows"]))
        raw, acceptance_rate, initial_plant = source_weight(plant, expected["truth_windows"], case["matched_leg"])
        threshold = raw * acceptance_rate
        assert threshold == Fraction(*map(int, case["target"]))
        if i >= len(solved):
            records.append({"id": case["id"], "status": "unrun"})
            continue
        found = solved[i]
        assert found["pin"] == pin and found["id"] == case["id"]
        alternate = literal_source(rows, periods, found["chart"])
        assert not any(mismatch_counts(alternate, windows))
        raw, match_rate, details = source_weight(alternate, windows, case["matched_leg"])
        ratio = (raw * match_rate) / threshold
        assert (ratio >= 1) == found["hit"]
        assert math.isclose(log_ratio(ratio), found["best_log10_ratio"], abs_tol=1e-10)
        before = literal_source(rows, periods, case["initial_chart"])
        before_raw, before_rate, before_details = source_weight(before, windows, case["matched_leg"])
        assert math.isclose(log_ratio(before_raw * before_rate / threshold), found["initial_log10_ratio"],
                            abs_tol=1e-10)
        records.append({**found, "status": "witness" if found["hit"] else "UNKNOWN",
                        "plant": initial_plant, "before": before_details, "after": details})
    summary = {"counts": Counter(record["status"] for record in records),
               "proposals": sum(record.get("proposals", 0) for record in records),
               "objective_audits": sum(record.get("objective_audits", 0) for record in records),
               "prior_improved": sum(r["best_log10_ratio"] > r["initial_log10_ratio"]
                                      for r in records if r["status"] != "unrun"),
               "reduced_support": sum(r["after"]["support"] < r["before"]["support"]
                                      for r in records if r["status"] != "unrun")}
    sc.write(REPORT, {"challenge_pin": pin, **summary, "records": records})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "verify"))
    args = parser.parse_args()
    task = {"prepare": prepare, "solve": solve, "verify": verify}[args.stage]
    sc.run_stage(f"support_search_{args.stage}", task, 60 if args.stage == "solve" else 0)
