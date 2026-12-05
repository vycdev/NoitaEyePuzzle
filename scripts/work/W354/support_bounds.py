"""Use all 4+5 panel splits to bound capped arbitrary-alphabet exception cases."""

import json
import signal
import subprocess
import sys
import time
from collections import Counter
from itertools import combinations

import exception_minimum as intervals
from screen import CAPS, PERIODS, RESULTS, inputs, matched_packet, set_cpu_limit, utc, write_receipt
from support_exceptions import kept, optimize_and_check, physical_witness
from support_minimum import FLAGS, run_child, total_cpu

BUDGET = 180


def aligned_menu(tapes, physical, prior):
    results = []
    checked = {(row["period"], row["cap"]): row["common_exceptions"] for row in prior}
    for period in PERIODS:
        counts = [sorted(Counter(rank for tape in tapes for rank in tape[phase::period]).values(),
                         reverse=True) for phase in range(period)]
        for cap in CAPS:
            retained = sum(sum(phase[:cap]) for phase in counts)
            replay = kept(physical, period, cap, (0,) * len(tapes))
            missed = sum(map(len, tapes)) - retained
            assert retained == replay and missed == checked.get((period, cap), missed)
            results.append({"period": period, "cap": cap, "exceptions": missed})
    return results


def aligned_only():
    started = utc()
    cpu_start = total_cpu()
    wall_start = time.monotonic()
    main_receipt = json.loads((RESULTS / "main.json").read_text())
    prior = json.loads((RESULTS / "support_exceptions.json").read_text())
    tapes, physical, _, hashes, _ = inputs()
    assert hashes == main_receipt["inputs"]
    eye = aligned_menu(tapes, physical, prior["eye"])
    control = prior["matched_histogram_control"]
    sample, _ = matched_packet("histogram", tapes, control["seed"])
    comparison = aligned_menu(sample, sample, control["table"])
    print(write_receipt("support_common.json", {
        "started_utc": started, "finished_utc": utc(),
        "cpu_seconds": total_cpu() - cpu_start, "wall_seconds": time.monotonic() - wall_start,
        "eye": eye, "matched_histogram_control": {"seed": control["seed"], "table": comparison},
    }))


def bound_case(tapes, physical, item, numeric, support, start_cpu):
    period, cap = item["period"], item["cap"]
    panels = set(range(len(tapes)))
    assert len(panels) == 9
    partitions = [(five, tuple(sorted(panels.difference(five))))
                  for five in combinations(range(len(tapes)), 5)]
    subcases = [tuple(group) for split in partitions for group in split]
    primary = [(period, cap, [tapes[i] for i in group], (0,) * len(group), 0)
               for group in subcases]
    replay = [(period, cap, [physical[i] for i in group], (0,) * len(group), 0)
              for group in subcases]
    checked = optimize_and_check(primary, replay, start_cpu, BUDGET)
    examined = [(a["independent_exceptions"] + b["independent_exceptions"], split, a, b)
                for split, a, b in zip(partitions, checked[::2], checked[1::2])]
    raw_lower = max(row[0] for row in examined)
    raw, (five, four), a, b = next(row for row in examined if row[0] == raw_lower)
    assert raw == raw_lower
    lower = max(item["exceptions_at_least"], raw_lower)

    candidates = [(0,) * len(tapes), numeric["origins"]]
    if support is not None:
        candidates.append(support["starts"])
    for rotation in range(period):
        trial = [0] * len(tapes)
        for group, row in ((five, a), (four, b)):
            offset = 0 if 0 in group else rotation
            for panel, start in zip(group, row["origins"]):
                trial[panel] = (start + offset) % period
        assert trial[0] == 0
        candidates.append(trial)
    origins = max(candidates, key=lambda origin: kept(physical, period, cap, origin))
    alphabets, missed = physical_witness(physical, period, cap, origins)
    upper = sum(missed)
    assert lower <= upper <= numeric["exceptions"]
    return {
        "period": period, "cap": cap, "lower": lower, "upper": upper,
        "tested_partitions": len(partitions), "tested_half_tuples": sum(row["split_tuples"] for row in checked),
        "chosen_split": [five, four], "checked_half_optima": [a, b],
        "partition_lower_counts": [row[0] for row in examined],
        "upper_witness": {"origins": origins, "phase_alphabets": alphabets,
                          "exceptions_by_panel": missed},
    }


def scan(tapes, physical, unresolved, interval_rows, support_rows, start_cpu):
    output = []
    numeric = {(row["period"], row["cap"]): row for row in interval_rows}
    support = {row["period"]: row for row in support_rows}
    for item in unresolved:
        period, cap = item["period"], item["cap"]
        try:
            row = bound_case(tapes, physical, item, numeric[period, cap], support.get(period), start_cpu)
        except TimeoutError:
            break
        except subprocess.CalledProcessError as error:
            if (error.returncode not in (-signal.SIGXCPU, -signal.SIGKILL)
                    or total_cpu() - start_cpu < BUDGET - 3):
                raise
            break
        output.append(row)
        print(f"{utc()} verified width {cap}, period {period}: {row['lower']}–{row['upper']} exceptions",
              flush=True)
    return output


def main():
    started = utc()
    start_cpu = total_cpu()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    arbitrary = json.loads((RESULTS / "support_exceptions.json").read_text())
    eye_open = arbitrary["eye_unresolved"]
    comparison_open = arbitrary["matched_histogram_control"]["unresolved"]
    if not eye_open and not comparison_open:
        return
    main_receipt = json.loads((RESULTS / "main.json").read_text())
    unwrapped = json.loads((RESULTS / "exception_minimum.json").read_text())
    support = json.loads((RESULTS / "support_minimum.json").read_text())
    try:
        assert not intervals.EXE.exists()
        build = run_child(["c++", *FLAGS, str(intervals.SOURCE), "-o", str(intervals.EXE)],
                          start_cpu, budget=BUDGET)
        assert not build.stderr
        tapes, physical, _, hashes, _ = inputs()
        assert hashes == main_receipt["inputs"]
        eye = scan(tapes, physical, eye_open, unwrapped["eye"], support["eye"], start_cpu)
        histogram = arbitrary["matched_histogram_control"]
        matched, _ = matched_packet("histogram", tapes, histogram["seed"])
        prior_control = unwrapped["matched_histogram_control"]
        assert prior_control["seed"] == histogram["seed"]
        comparison = scan(matched, matched, comparison_open, prior_control["eye_like_menu"],
                          [], start_cpu)
        result = {
            "started_utc": started, "finished_utc": utc(),
            "cpu_seconds": total_cpu() - start_cpu,
            "wall_seconds": time.monotonic() - wall_start,
            "budget_cpu": BUDGET, "eye": eye, "eye_unbounded_beyond_floor": len(eye_open) - len(eye),
            "matched_histogram_control": {"seed": histogram["seed"], "table": comparison,
                                          "unbounded_beyond_floor": len(comparison_open) - len(comparison)},
        }
        print(write_receipt("support_bounds.json", result), flush=True)
        print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")
    finally:
        intervals.EXE.unlink(missing_ok=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--common-only"]:
        aligned_only()
    else:
        main()
