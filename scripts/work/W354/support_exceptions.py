"""Verify exact exceptions when each phase may use any K distinct glyphs."""

import json
import random
import signal
import subprocess
import time
from collections import Counter
from itertools import combinations, product

import exception_minimum as intervals
import support_minimum as distinct
from cardinality import regenerate_plant
from replay import occupied
from screen import CAPS, PERIODS, RESULTS, inputs, matched_packet, set_cpu_limit, utc, write_receipt

SEED = 202612053547
BUDGET = 600


def physical_witness(tapes, period, cap, origins):
    alphabets, missed = [], [0] * len(tapes)
    for phase in occupied(tapes, period, origins):
        counts = Counter(rank for rank, _, _ in phase)
        bank = sorted(counts, key=lambda rank: (-counts[rank], rank))[:cap]
        allowed = set(bank)
        alphabets.append(sorted(bank))
        for rank, panel, _ in phase:
            missed[panel] += rank not in allowed
    return alphabets, missed


def kept(tapes, period, cap, origins):
    return sum(map(len, tapes)) - sum(physical_witness(tapes, period, cap, origins)[1])


def optimize_and_check(primary, physical, start_cpu, budget=BUDGET, fast=False):
    args = {"support": "fast" if fast else True, "budget": budget}
    optima = intervals.native("optimize", primary, start_cpu, **args)
    replay_cases = [(period, cap, tapes, row[4:], row[0])
                    for (period, cap, tapes, _, _), row in zip(physical, optima)]
    replays = intervals.native("replay", replay_cases, start_cpu, **args)
    records = []
    for (period, cap, tapes, starts, retained), opt, replay in zip(replay_cases, optima, replays):
        _, prefix_checks, pruned, improved, *_ = opt
        valid, seen, domain, merged = replay
        assert valid == 1 and seen == domain == pruned + improved == period ** (len(tapes) - 1)
        assert len(starts) == len(tapes) and starts[0] == 0
        assert all(0 <= start < period for start in starts)
        alphabets, missed = physical_witness(tapes, period, cap, starts)
        total = sum(map(len, tapes))
        assert total - sum(missed) == retained
        aligned = kept(tapes, period, cap, (0,) * len(tapes))
        records.append({
            "period": period, "cap": cap, "common_exceptions": total - aligned,
            "independent_exceptions": sum(missed), "origins": starts,
            "phase_alphabets": alphabets, "exceptions_by_panel": missed,
            "prefix_checks": prefix_checks, "pruned_tuples": pruned, "record_improvements": improved,
            "split_tuples": domain, "split_merged_tuples": merged,
        })
    return records


def qualify_tiny(start_cpu, budget=BUDGET, fast=False):
    rng = random.Random(SEED)
    cases, expected = [], []
    tuple_count = 0
    for _ in range(192):
        palette = rng.randrange(3, 10)
        cap = rng.randrange(1, palette + 1)
        period = rng.randrange(2, 5)
        tapes = [tuple(rng.randrange(palette) for _ in range(rng.randrange(1, 10)))
                 for _ in range(rng.randrange(2, 5))]
        candidates = [set(bank) for bank in combinations(range(palette), cap)]
        candidates_scores = []
        for suffix in product(range(period), repeat=len(tapes) - 1):
            phases = occupied(tapes, period, (0, *suffix))
            score = sum(max(sum(cell[0] in bank for cell in phase)
                            for bank in candidates) for phase in phases)
            candidates_scores.append(score)
            tuple_count += 1
        expected.append((sum(map(len, tapes)) - candidates_scores[0],
                         sum(map(len, tapes)) - max(candidates_scores)))
        cases.append((period, cap, tapes, (0,) * len(tapes), 0))
    result = optimize_and_check(cases, cases, start_cpu, budget, fast)
    assert [(row["common_exceptions"], row["independent_exceptions"]) for row in result] == expected

    # Force the native largest-multiplicity fallback with a >63-count label.
    high_count = [(2, 1, [(7,) * 130, (8,) * 130], (0, 0), 0)]
    row, = optimize_and_check(high_count, high_count, start_cpu, budget, fast)
    assert row["common_exceptions"] == row["independent_exceptions"] == 130
    return tuple_count


def qualify_plants(main_receipt, start_cpu):
    cases = []
    for row in main_receipt["plants"]:
        tapes = regenerate_plant(row)
        period, cap, origins = row["period"], row["width"], row["planted_origins"]
        assert kept(tapes, period, cap, origins) == sum(map(len, tapes))
        cases.append((period, cap, tapes, origins, 0))
    results = optimize_and_check(cases, cases, start_cpu)
    assert all(row["independent_exceptions"] == 0 for row in results)
    return results


def scan(tapes, physical, support, unwrapped, start_cpu):
    exact, unresolved = [], []
    limits = {row["period"]: row for row in support}
    numeric = {(row["period"], row["cap"]): row for row in unwrapped}
    budget_reached = False
    for period in PERIODS:
        for cap in CAPS:
            support_row = limits[period]
            cap_lower = max(0, support_row["independent"] - cap)
            if budget_reached:
                unresolved.append({"period": period, "cap": cap, "exceptions_at_least": cap_lower})
                continue
            interval_row = numeric.get((period, cap))
            initial = [(0,) * len(tapes), support_row["starts"]]
            if interval_row is not None:
                initial.append(interval_row["origins"])
            origins = max(initial, key=lambda starts: kept(physical, period, cap, starts))
            try:
                primary = [(period, cap, tapes, origins, 0)]
                raw = [(period, cap, physical, origins, 0)]
                answer, = optimize_and_check(primary, raw, start_cpu)
            except TimeoutError:
                budget_reached = True
            except subprocess.CalledProcessError as error:
                if (error.returncode not in (-signal.SIGXCPU, -signal.SIGKILL)
                        or distinct.total_cpu() - start_cpu < BUDGET - 3):
                    raise
                budget_reached = True
            if budget_reached:
                unresolved.append({"period": period, "cap": cap, "exceptions_at_least": cap_lower})
                continue
            assert answer["independent_exceptions"] >= cap_lower
            assert answer["common_exceptions"] >= max(0, support_row["common"] - cap)
            if interval_row is not None:
                assert answer["independent_exceptions"] <= interval_row["exceptions"]
            exact.append(answer)
        print(f"{utc()} pooled arbitrary-alphabet exception checks through period {period}",
              flush=True)
    return exact, unresolved


def main():
    started = utc()
    start_cpu = distinct.total_cpu()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    main_receipt = json.loads((RESULTS / "main.json").read_text())
    bounds = json.loads((RESULTS / "exceptions.json").read_text())
    unwrapped = json.loads((RESULTS / "exception_minimum.json").read_text())
    support = json.loads((RESULTS / "support_minimum.json").read_text())
    try:
        for source, binary in ((intervals.SOURCE, intervals.EXE), (distinct.SOURCE, distinct.EXE)):
            assert not binary.exists()
            build = distinct.run_child(["c++", *distinct.FLAGS, str(source), "-o", str(binary)],
                                       start_cpu, budget=BUDGET)
            assert not build.stderr
        tiny = qualify_tiny(start_cpu)
        plants = qualify_plants(main_receipt, start_cpu)
        print(f"{utc()} arbitrary alphabets qualified on {tiny} tiny tuples and {len(plants)} plants",
              flush=True)
        tapes, physical, _, hashes, _ = inputs()
        assert hashes == main_receipt["inputs"]
        control = bounds["histogram_controls"][0]
        sample, attempts = matched_packet("histogram", tapes, control["seed"])
        assert attempts == control["attempts"] and control["seed"] == unwrapped["matched_histogram_control"]["seed"]
        sample_support = distinct.check_menu(distinct.full_menu(sample),
                                             distinct.full_menu(sample), start_cpu)
        eye, eye_unresolved = scan(tapes, physical, support["eye"], unwrapped["eye"], start_cpu)
        comparison, control_unresolved = scan(sample, sample, sample_support,
                                              unwrapped["matched_histogram_control"]["eye_like_menu"],
                                              start_cpu)
        receipt = {
            "started_utc": started, "finished_utc": utc(),
            "cpu_seconds": distinct.total_cpu() - start_cpu,
            "wall_seconds": time.monotonic() - wall_start,
            "seed": SEED, "budget_cpu": BUDGET, "tiny_cases": 192,
            "literal_tiny_tuples": tiny, "large_multiplicity_control": True,
            "plants": plants, "eye": eye, "eye_unresolved": eye_unresolved,
            "matched_histogram_control": {"seed": control["seed"], "table": comparison,
                                          "unresolved": control_unresolved},
        }
        print(write_receipt("support_exceptions.json", receipt), flush=True)
        for row in eye:
            print(row["period"], row["cap"], row["common_exceptions"], row["independent_exceptions"])
        print(f"{receipt['cpu_seconds']:.3f} CPU s / {receipt['wall_seconds']:.3f} wall s")
    finally:
        intervals.EXE.unlink(missing_ok=True)
        distinct.EXE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
