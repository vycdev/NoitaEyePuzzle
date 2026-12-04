"""Fit long-alias plants drawn from the exact calibration-preserving schedule prior."""

import argparse
import bisect
import hashlib
import itertools
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

from anchor_selection import compare, reenact
from anchors import solve_window, stream
from atlas import pair_catalog
from common import HOLD, LENGTHS, SIZE, Budget, checked_load, file_pin, load, save, verified_menu
from datasets import ENDPOINTS, WITNESSES, conditional_choices, prepare_packet, reference_cases
from evaluate import verify_supply
from holdout import minimax_supply
from physical import audit
from study import BULK, NOTE, RESULTS, pins, time_fields


DRAWS = 80
POPULATION = RESULTS / "population.json"
COUNTS = BULK / "population-counts.txt"
PRIOR_RUNS = ("eligibility", "history", "transfer", "finite_audit", "ceiling", "selectors", "coordinate",
              "atlas", "prior_selection", "alias_geometry", "holdout", "population", "selector_audit")


def receipt(stage):
    return BULK / f"weighted-{stage}.json"


def row_path(stage):
    return BULK / f"weighted-{stage}-rows.json.gz"


def stage_budget(previous, stage):
    end = previous["limit"]
    ratio = {"prepare": .75, "seal": .79, "replay": .978, "score": 1.0}[stage]
    return Budget(used=previous.get("used_cpu_seconds", 0), limit=end * ratio)


def prior_time():
    rows = [load(RESULTS / f"{name}.json") for name in PRIOR_RUNS]
    return sum(row.get("used_cpu_seconds", row["cpu_seconds"]) for row in rows)


def write(stage, utc, previous, rows, budget, limit, extra=None):
    save(row_path(stage), rows)
    save(receipt(stage), {"utc": utc, "previous": file_pin(receipt(previous)) if previous else None,
                         "rows": file_pin(row_path(stage)), "completed": len(rows),
                         "limit": limit, **time_fields(budget), **(extra or {})})
    print(f"Weighted {stage}: {len(rows)} packets, {budget.elapsed:.2f} CPU seconds", flush=True)


def stage_input(stage, previous):
    info = load(receipt(previous))
    return info, checked_load(row_path(previous), info["rows"]), stage_budget(info, stage)


def cumulative_weights(cases, menu, population):
    assert file_pin(COUNTS) == population["compiled_result"] and not population["unknown"]
    weights = [[] for _ in cases]
    with COUNTS.open(encoding="ascii") as source:
        for index, line in enumerate(source):
            columns = list(map(int, line.split()))
            assert columns[0] == index
            for j in range(len(cases)):
                weights[j].append(math.prod(columns[2 + 9 * j:10 + 9 * j]))
    for j, values in enumerate(weights):
        assert len(values) == len(menu) and sum(values) == population["summaries"][j]["value_sum"]
    return [list(itertools.accumulate(values)) for values in weights]


def prepare(utc):
    charged = prior_time()
    limit = min(587.0, 2390.0 - charged)
    if limit <= 0:
        raise ValueError(f"No fitting budget remains after {charged:.3f} CPU seconds")
    budget = stage_budget({"limit": limit}, "prepare")
    menu = verified_menu("FI30")
    verse, choices, earlier = reference_cases(load(WITNESSES), load(ENDPOINTS), menu)
    cases = list(pair_catalog(earlier))
    cumulative = cumulative_weights(cases, menu, load(POPULATION))
    denominator = math.prod(len(pool) for pool in choices)
    cache, packets, answers = {}, [], []
    try:
        for draw in range(DRAWS):
            for j, (case, weights) in enumerate(zip(cases, cumulative)):
                budget.check()
                name = f"weighted:{case['index']}:{draw}"
                choose = stream(f"{name}:schedule")
                index = bisect.bisect_right(weights, choose.randrange(weights[-1]))
                schedule = menu[index]
                key = j, index
                design = {**case, "planted": schedule, "planted_index": index}
                if key not in cache:
                    conditional, statistic = conditional_choices(design, verse, choices, budget)
                    mass = weights[index] - (weights[index - 1] if index else 0)
                    assert Fraction(mass, denominator) == Fraction(*statistic["probability_ratio"])
                    assert all(conditional)
                    cache[key] = conditional
                if draw % 2:
                    design["actual"], design["wrong"] = design["wrong"], design["actual"]
                select = stream(f"{name}:context")
                calibration = [verse[at:at + length]
                               for eligible, length in zip(cache[key], LENGTHS) for at in [select.choice(eligible)]]
                deck = list(range(SIZE))
                stream(f"{name}:deck").shuffle(deck)
                packet, answer = prepare_packet(name, design, calibration, deck, [design["horizon"]], menu, budget)
                packet["minimax"] = minimax_supply(packet, answer, menu)
                packets.append(packet)
                answers.append(answer)
                if len(packets) % 80 == 0:
                    print(f"Weighted prepared {len(packets)}/{DRAWS * len(cases)}", flush=True)
    except TimeoutError:
        pass
    reveal = BULK / "weighted-reveal.json.gz"
    save(reveal, answers)
    fixed = NOTE.read_text().split("### Follow-up 13", 1)[1].split("\n### Follow-up 12", 1)[0]
    write("prepare", utc, None, packets, budget, limit, {
        "protocol": hashlib.sha256(fixed.encode()).hexdigest(), "expected": DRAWS * len(cases),
        "rechecked_pair_schedules": len(cache), "reveal": file_pin(reveal), "prior_cpu_seconds": charged,
        "code": file_pin(Path(__file__)), "shared": pins(), "population": file_pin(POPULATION),
    })


def seal(utc):
    prep, packets, budget = stage_input("seal", "prepare")
    assert prep["code"] == file_pin(Path(__file__)) and prep["shared"] == pins()
    menu = verified_menu("FI30")
    output = {}
    for packet in packets:
        try:
            budget.check()
            fits = {idx: dict(v) for idx, v in packet["fits"]}
            h = str(packet["targets"][0][0])
            base = solve_window(packet["candidates"], packet["targets"], fits, menu, packet, budget)
            mini = solve_window(packet["candidates"], packet["targets"], fits, menu,
                                {"chron": packet["minimax"], "uniform": []}, budget)
            output[packet["id"]] = {"arm": base[h], "minimax4": mini[h]["chron4"]}
        except TimeoutError:
            break
    write("seal", utc, "prepare", output, budget, prep["limit"])


def replay(utc):
    sealed, outcomes, budget = stage_input("replay", "seal")
    prep = checked_load(receipt("prepare"), sealed["previous"])
    packets = checked_load(row_path("prepare"), prep["rows"])
    menu = verified_menu("FI30")
    output = {}
    for packet in packets:
        name = packet["id"]
        if name not in outcomes:
            continue
        try:
            budget.check()
            row = outcomes[name]
            counts = Counter()
            h = str(packet["targets"][0][0])
            audit(packet, {h: row["arm"]}, menu, budget, counts)
            counts.update(reenact(packet, {"minimax4": row["minimax4"]}, {"minimax4": packet["minimax"]}, menu, budget))
            output[name] = counts
            if len(output) % 80 == 0:
                print(f"Weighted verified {len(output)}", flush=True)
        except TimeoutError:
            break
    write("replay", utc, "seal", output, budget, prep["limit"])


def score(utc):
    audited, checks, budget = stage_input("score", "replay")
    sealed = checked_load(receipt("seal"), audited["previous"])
    prep = checked_load(receipt("prepare"), sealed["previous"])
    rows = checked_load(row_path("seal"), sealed["rows"])
    packets = {p["id"]: p for p in checked_load(row_path("prepare"), prep["rows"])}
    answers = checked_load(BULK / "weighted-reveal.json.gz", prep["reveal"])
    menu = verified_menu("FI30")
    scored = set()
    by_case = {}
    for answer in answers:
        name = answer["id"]
        if name not in checks:
            continue
        try:
            budget.check()
            packet = packets[name]
            verify_supply(packet, answer, menu)
            true, planted = answer["actual_index"], answer["planted"]
            both = rows[name]["arm"]
            assert planted in both["base"]["schedules"][1 - true]
            h = packet["targets"][0][0]
            hold = answer["glyphs"][-1][h:h + HOLD]
            scope = by_case.setdefault(str(answer["case"]), {"minimax4": Counter(), "uniform4": Counter(),
                                                              "replay": Counter(), "completed": 0, "horizon": h})
            scope["replay"].update(checks[name])
            for label, forecast in (("uniform4", both["uniform4"]), ("minimax4", rows[name]["minimax4"])):
                if both["chron4"] is None or forecast is None:
                    scope[label]["dose_unavailable"] += 1
                    continue
                assert planted in forecast["schedules"][true]
                scope[label].update(compare(forecast, both["chron4"], true, hold))
            scope["completed"] += 1
            scored.add(name)
        except TimeoutError:
            break
    save(RESULTS / "weighted.json", {"utc": utc, "prepare": prep, "seal": sealed, "replay": audited,
                                     "scored": len(scored), "by_case": by_case,
                                     "unknown": prep["expected"] - len(scored), **time_fields(budget)})
    print(f"Weighted scored {len(scored)} packets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "seal", "replay", "score"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    globals()[args.stage](args.utc)
