"""Check whether a short compatible clause calendar is common under both nulls."""

import json
import random
from time import perf_counter

from scripts.work.W069.branch_charts import expected_depth, synthetic_filler
from scripts.work.W069.clock_charts import bit_engine, canonical_shapes, compile_geometry, phase
from scripts.work.W069.literal_extent import ROW_CAP, suffix_null
from scripts.work.W069.periodic_extent import anchored_domains, early_avoidance, full_placement_replay
from scripts.work.W069.screen import (
    NULL_DRAWS,
    PROPOSAL_CAP,
    RESULTS,
    SHUFFLED,
    STARTS,
    WIDTH,
    clock_null,
    contract_digest,
    corpus,
    has_double,
    opening_depths,
    replace,
    scan,
    write_receipt,
)
from itertools import chain, combinations


FUTILITY_EXTREME = 20
CAP_SECONDS = 1800
CLOCK_SEED = 20261204269
SUFFIX_SEED = 20261204369
CONTROL_SEED = 20261204469
SHAPES = tuple(sorted(canonical_shapes(WIDTH), key=lambda shape: (-len(set(shape)), shape)))


def as_witness(bodies, period, shape, invocation, sites):
    assert full_placement_replay(shape, invocation, bodies, period, sites)
    return {"period": period, "shape": shape, "anchor_alias": invocation, "starts": sites,
            "repeat_cells": WIDTH - len(set(shape))}


def literal_witness(bodies, min_repeats):
    _, matches = scan(bodies)
    for word, options in sorted(matches.items()):
        if WIDTH - len(set(word)) < min_repeats:
            continue
        sites = [choices[0] for choices in options]
        if len(set(sites)) == 1:
            i = next(i for i, choices in enumerate(options) if len(choices) > 1)
            sites[i] = options[i][1]
        aliases = {}
        shape = tuple(aliases.setdefault(symbol, len(aliases)) for symbol in word)
        invocation = aliases.get(bodies[0][0], len(aliases))
        return as_witness(bodies, 1, shape, invocation, tuple(sites))
    return None


def first_eligible(bodies, maximum_period, minimum_repeats, check_cap):
    literal = literal_witness(bodies, minimum_repeats if maximum_period == 1 else 0)
    if literal is not None:
        return literal
    for period in range(2, maximum_period + 1):
        geometry = compile_geometry(bodies, STARTS, WIDTH, period)
        for shape in SHAPES:
            check_cap()
            distinct = len(set(shape))
            if period == maximum_period and WIDTH - distinct < minimum_repeats:
                continue
            preview = bit_engine(shape, geometry, STARTS, check_cap)
            if preview is None:
                continue
            for invocation in range(distinct + 1):
                domains = anchored_domains(shape, invocation, bodies, STARTS, period)
                sites = bit_engine(shape, geometry, STARTS, check_cap, extra_domains=domains,
                                   accept=lambda chosen: early_avoidance(shape, invocation, bodies, period, chosen))
                if sites is not None:
                    return as_witness(bodies, period, shape, invocation, sites)
    return None


def controls(check_cap):
    rng = random.Random(CONTROL_SEED)
    prepared = synthetic_filler()
    depth = tuple(expected_depth(i, j) for i, j in combinations(range(len(prepared)), 2))
    shapes = tuple(shape for shape in SHAPES if 2 <= len(set(shape)) <= WIDTH - 2)
    grades = []
    for period in range(2, 6):
        for case in range(8):
            shape = rng.choice(shapes)
            starts = ()
            while len(set(starts)) < 2:
                starts = ((rng.randint(5, 15),) * 3
                          + (rng.randint(6, 15), rng.randint(10, 15), rng.randint(6, 15))
                          + (rng.randint(10, 14),) * 3)
            clause = tuple(55 + symbol for symbol in shape)
            source = tuple(replace(body, start, clause) for body, start in zip(prepared, starts))
            for proposal in range(1, 257):
                check_cap()
                charts = [rng.sample(range(83), 83) for _ in range(period)]
                bodies = tuple(tuple(charts[phase(t, period)][symbol] for t, symbol in enumerate(body))
                               for body in source)
                if not any(has_double(body) for body in bodies):
                    break
            else:
                raise RuntimeError("could not generate a repeat-free topology-matched plant")
            assert depth == opening_depths(tuple((100 + i,) + body for i, body in enumerate(bodies)))
            planted = as_witness(bodies, period, shape, len(set(shape)), starts)
            inferred = first_eligible(bodies, period, planted["repeat_cells"], check_cap)
            assert inferred is not None
            grades.append({"case": case, "true_period": period, "planted_repeats": planted["repeat_cells"],
                           "chart_proposals": proposal, "found_period": inferred["period"],
                           "found_repeats": inferred["repeat_cells"]})
    return grades


def eye_threshold():
    previous = json.loads((RESULTS / "periodic_extent.json").read_text(encoding="utf-8"))
    for record in previous["results"]:
        period = record["period"]
        if period is not None and record["compatible"]:
            first = min(int(count) for count in record["by_distinct_symbols"])
            return period, WIDTH - first
    return None


def main():
    start = perf_counter()

    def check_cap():
        if perf_counter() - start > CAP_SECONDS:
            raise TimeoutError("W069 short-period null analysis reached its fixed time cap")

    protocol = contract_digest("Follow-up F fixed before running: calibrate short-period compatibility")
    rank = eye_threshold()
    receipt = {"contract_sha256": protocol, "eye_threshold": rank, "time_cap_seconds": CAP_SECONDS,
               "planned_draws_per_arm": NULL_DRAWS, "futility_count": FUTILITY_EXTREME,
               "seeds": {"clock": CLOCK_SEED, "suffix": SUFFIX_SEED, "control": CONTROL_SEED}}
    if rank is None:
        receipt["status"] = "no_completed_compatible_finite_period"
        write_receipt("periodic_null.json", receipt)
        print(json.dumps(receipt))
        return

    arm_results = {name: {"evaluated": 0, "accepted_proposal_ids_or_row_attempts": [],
                          "replayed_extremes": [], "status": "running"} for name in ("clock", "suffix")}
    receipt["arms"] = arm_results
    try:
        receipt["synthetic_controls"] = controls(check_cap)
        rows, _ = corpus()
        labels = sorted(set(chain.from_iterable(rows)))
        assert first_eligible(tuple(row[1:] for row in rows), *rank, check_cap) is not None
        generators = {"clock": clock_null(rows, labels, SHUFFLED, random.Random(CLOCK_SEED),
                                          NULL_DRAWS, PROPOSAL_CAP),
                      "suffix": suffix_null(rows, random.Random(SUFFIX_SEED), NULL_DRAWS, ROW_CAP)}
        while any(row["status"] == "running" for row in arm_results.values()):
            for arm, result in arm_results.items():
                if result["status"] != "running":
                    continue
                check_cap()
                packet = next(generators[arm], None)
                if packet is None:
                    result["status"] = "complete" if result["evaluated"] == NULL_DRAWS else "proposal_capped"
                    continue
                proposal, raw = packet
                witness = first_eligible(tuple(row[1:] for row in raw), *rank, check_cap)
                result["evaluated"] += 1
                result["accepted_proposal_ids_or_row_attempts"].append(proposal)
                if witness is not None:
                    result["replayed_extremes"].append({"draw": result["evaluated"], "witness": witness})
                    if len(result["replayed_extremes"]) == FUTILITY_EXTREME:
                        result["status"] = "futility"
    except TimeoutError:
        for result in arm_results.values():
            if result["status"] == "running":
                result["status"] = "time_capped"
    for result in arm_results.values():
        extremes = len(result["replayed_extremes"])
        result["inclusive_lower_bound"] = (1 + extremes) / (1 + NULL_DRAWS)
        result["completed_inclusive_tail"] = result["inclusive_lower_bound"] if result["status"] == "complete" else None
    receipt["runtime_seconds"] = perf_counter() - start
    write_receipt("periodic_null.json", receipt)
    print(json.dumps({"threshold": rank, "arms": {arm: {"evaluated": result["evaluated"],
                      "extremes": len(result["replayed_extremes"]), "status": result["status"]}
                      for arm, result in arm_results.items()}, "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
