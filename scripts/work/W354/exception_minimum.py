"""Verify exact free-start exception counts, retaining prior bounds on a cap."""

import json
import random
import signal
import subprocess
import time
from itertools import product
from pathlib import Path

from cardinality import regenerate_plant
from exceptions import evaluate_counts, phase_counts, raw_window_exceptions, replay_count, sorted_rows
from replay import occupied
from screen import BULK, PALETTE, RESULTS, inputs, matched_packet, set_cpu_limit, utc, write_receipt
from support_minimum import FLAGS, run_child, total_cpu

SEED = 202612053546
BUDGET = 750
SOURCE = Path(__file__).with_suffix(".cpp")
EXE = BULK / "exception_minimum"


def native(mode, cases, start_cpu, support=False, budget=BUDGET):
    payload = [str(len(cases))]
    for period, cap, tapes, origins, target in cases:
        payload.append(f"{period} {cap} {len(tapes)} {target}")
        payload.append(" ".join(map(str, origins)))
        payload.extend(" ".join(map(str, (len(tape), *tape))) for tape in tapes)
    command = [str(EXE), mode]
    if support:
        command.append("support_fast" if support == "fast" else "support")
    child = run_child(command, start_cpu, "\n".join(payload) + "\n", budget)
    rows = [list(map(int, row.split())) for row in child.stdout.splitlines()]
    assert len(rows) == len(cases)
    return rows


def optimize_and_check(primary, physical, start_cpu):
    answers = native("optimize", primary, start_cpu)
    replay_cases = [(period, cap, tapes, row[4:], row[0])
                    for (period, cap, tapes, _, _), row in zip(physical, answers)]
    checked = native("replay", replay_cases, start_cpu)
    receipts = []
    for (period, cap, tapes, origins, retained), opt, replay in zip(replay_cases, answers, checked):
        _, prefix_checks, pruned, improved, *_ = opt
        valid, seen, domain, merged = replay
        assert valid == 1 and seen == domain == pruned + improved == period ** (len(tapes) - 1)
        assert len(origins) == len(tapes) and origins[0] == 0
        assert all(0 <= start < period for start in origins)
        raw = sorted_rows(tapes, period)
        assert replay_count(raw, period, cap, origins) == retained
        count, starts = evaluate_counts(phase_counts(tapes, period, cap, PALETTE), period, origins)
        missed = raw_window_exceptions(tapes, cap, period, origins, starts)
        assert count == retained == sum(map(len, tapes)) - sum(missed)
        receipts.append({
            "period": period, "cap": cap, "exceptions": sum(missed), "origins": origins,
            "interval_starts": starts, "exceptions_by_panel": missed,
            "prefix_checks": prefix_checks, "pruned_tuples": pruned, "record_improvements": improved,
            "split_tuples": domain, "split_merged_tuples": merged,
        })
    return receipts


def qualify_tiny(start_cpu):
    rng = random.Random(SEED)
    cases, expected = [], []
    tuples = 0
    for _ in range(192):
        palette = rng.randrange(3, 10)
        cap = rng.randrange(1, palette + 1)
        period = rng.randrange(2, 5)
        tapes = [tuple(rng.randrange(palette) for _ in range(rng.randrange(1, 10)))
                 for _ in range(rng.randrange(2, 5))]
        score = 0
        for suffix in product(range(period), repeat=len(tapes) - 1):
            phases = occupied(tapes, period, (0, *suffix))
            score = max(score, sum(max(sum(start <= entry[0] < start + cap for entry in phase)
                                       for start in range(palette - cap + 1)) for phase in phases))
            tuples += 1
        expected.append(sum(map(len, tapes)) - score)
        cases.append((period, cap, tapes, (0,) * len(tapes), 0))
    result = optimize_and_check(cases, cases, start_cpu)
    assert [row["exceptions"] for row in result] == expected
    return tuples


def qualify_plants(main_receipt, start_cpu):
    cases = []
    for row in main_receipt["plants"]:
        if row["kind"] == "unwrapped":
            tapes = regenerate_plant(row)
            cases.append((row["period"], row["width"], tapes, row["planted_origins"], 0))
    results = optimize_and_check(cases, cases, start_cpu)
    assert all(row["exceptions"] == 0 for row in results)
    return results


def scan(tapes, physical, baselines, start_cpu):
    exact = []
    for row in baselines:
        period = row["period"]
        cap = row["cap"]
        origins = row["upper_witness"]["origins"]
        primary = [(period, cap, tapes, origins, 0)]
        raw = [(period, cap, physical, origins, 0)]
        try:
            answer, = optimize_and_check(primary, raw, start_cpu)
        except TimeoutError:
            break
        except subprocess.CalledProcessError as error:
            if error.returncode not in (-signal.SIGXCPU, -signal.SIGKILL):
                raise
            if total_cpu() - start_cpu < BUDGET - 3:
                raise
            break
        assert row["shared_free_lower"] <= answer["exceptions"] <= row["shared_free_upper"]
        exact.append(answer)
        if cap == 30:
            print(f"{utc()} verified exact exception counts through period {period}", flush=True)
    return exact


def main():
    started = utc()
    start_cpu = total_cpu()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    main_receipt = json.loads((RESULTS / "main.json").read_text())
    bounds = json.loads((RESULTS / "exceptions.json").read_text())
    try:
        assert not EXE.exists()
        build = run_child(["c++", *FLAGS, str(SOURCE), "-o", str(EXE)], start_cpu, budget=BUDGET)
        assert not build.stderr
        tiny = qualify_tiny(start_cpu)
        plants = qualify_plants(main_receipt, start_cpu)
        print(f"{utc()} exact exceptions qualified on {tiny} tiny tuples and {len(plants)} plants",
              flush=True)

        tapes, physical, _, hashes, _ = inputs()
        assert hashes == main_receipt["inputs"]
        eye = scan(tapes, physical, bounds["eye"], start_cpu)
        control = bounds["histogram_controls"][0]
        sample, attempts = matched_packet("histogram", tapes, control["seed"])
        assert attempts == control["attempts"]
        comparison = scan(sample, sample, control["table"], start_cpu)
        result = {
            "started_utc": started, "finished_utc": utc(),
            "cpu_seconds": total_cpu() - start_cpu,
            "wall_seconds": time.monotonic() - wall_start,
            "seed": SEED, "budget_cpu": BUDGET, "compiler_flags": FLAGS, "tiny_cases": 192,
            "literal_tiny_tuples": tiny, "plants": plants,
            "matched_histogram_control": {"seed": control["seed"], "eye_like_menu": comparison},
            "eye": eye, "eye_settings_unresolved": len(bounds["eye"]) - len(eye),
            "control_settings_unresolved": len(control["table"]) - len(comparison),
        }
        print(write_receipt("exception_minimum.json", result), flush=True)
        for row in eye:
            print(row["period"], row["cap"], row["exceptions"])
        print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")
    finally:
        EXE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
