"""Certify lower bounds for any chart without reconstructing the chart or text."""

import itertools
import os
import random
import subprocess
import time
from pathlib import Path

import replay
from screen import GENERATED, LENGTHS, MASTER_SEED, MODULUS, NAMES, PHYSICAL_PATH, RESULTS
from screen import read_eyes, write_json
from support import SCHEDULES

PLANT_SEED = MASTER_SEED + 3_000_000
TARGETS = (30, 40)
OFFSET_CAP = 20_000_000
EXACT_ATTEMPTS = (MODULUS - 1) * (MODULUS - 2) * (MODULUS - 3)
STATE = {0: "rejected", 1: "subset_compatible", 2: "capped"}


def build():
    source = Path(__file__).with_name("union_bound.c")
    GENERATED.mkdir(parents=True, exist_ok=True)
    binary = GENERATED / "union_bound"
    env = {**os.environ, "TMPDIR": str(GENERATED)}
    subprocess.run(
        ["cc", "-O3", "-std=c17", "-Wall", "-Wextra", "-Werror", str(source), "-o", str(binary)],
        check=True, env=env, timeout=60,
    )
    return binary


def execute(binary, mode, jobs):
    if not jobs:
        return []
    lines = []
    for modulus, target, shapes in jobs:
        lines.append(f"{modulus} {target} {len(shapes)}")
        for shape in shapes:
            lines.append(" ".join(map(str, [len(shape), *sorted(shape)])))
    output = subprocess.run(
        [str(binary), mode], input="\n".join(lines) + "\n",
        capture_output=True, text=True, check=True, timeout=180,
    ).stdout
    counts = [tuple(map(int, row.split())) for row in output.splitlines()]
    assert len(counts) == len(jobs)
    return counts


def residue_sets(bodies, steps, phase):
    supports = {}
    for body in bodies:
        negative = 0
        for t, glyph in enumerate(body):
            supports.setdefault(glyph, set()).add(negative)
            negative = (negative - steps[(t + phase) % len(steps)]) % MODULUS
    return supports


def replay_sets(bodies, steps, phase):
    observed = {glyph for body in bodies for glyph in body}
    clock_values = [
        (-replay.prefix(steps, t, phase)) % MODULUS
        for t in range(max(map(len, bodies)))
    ]
    return {
        glyph: {clock_values[t] for body in bodies for t, cell in enumerate(body) if cell == glyph}
        for glyph in observed
    }


def strongest_six(supports):
    return sorted(supports, key=lambda glyph: (-len(supports[glyph]), glyph))[:6]


def exhaustive_controls(binary, rng):
    modulus = 5
    assignments = list(itertools.permutations(range(modulus)))
    jobs, expected = [], []
    for width in (4, 5):
        for _ in range(512):
            shapes = [{r for r in range(modulus) if rng.getrandbits(1)} for _ in range(width)]
            minimum = min(
                len({(r + offset) % modulus for offset, shape in zip(full, shapes) for r in shape})
                for full in assignments
            )
            if width == 4:
                jobs.append((modulus, -1, shapes))
                expected.append(minimum)
            for k in range(modulus + 1):
                jobs.append((modulus, k, shapes))
                expected.append(int(minimum <= k))
    for mode in ("union", "absence"):
        assert [value for value, _ in execute(binary, mode, jobs)] == expected
    return {"cases": 1024, "jobs_per_implementation": len(jobs)}


def planted_controls(binary, rng):
    records, jobs_four, jobs_six = [], [], []
    for name, steps in SCHEDULES.items():
        wheel = rng.sample(range(MODULUS), MODULUS)
        palette = rng.sample(range(MODULUS), 30)
        phase = rng.randrange(len(steps))
        reset = rng.randrange(MODULUS)
        bodies = [
            [wheel[(palette[t % 30] + replay.prefix(steps, t, phase) + reset) % MODULUS]
             for t in range(length - 1)]
            for length in LENGTHS
        ]
        supports = residue_sets(bodies, steps, phase)
        assert supports == replay_sets(bodies, steps, phase)
        labels = strongest_six(supports)
        assert all((wheel.index(label) + r - reset) % MODULUS in palette
                   for label in labels for r in supports[label])
        selected = [supports[label] for label in labels]
        jobs_four.append((MODULUS, -1, selected[:4]))
        jobs_six.append((MODULUS, 30, selected))
        records.append({"schedule": name, "phase": phase})
    for mode in ("union", "absence"):
        four = execute(binary, mode, jobs_four)
        six = execute(binary, mode, jobs_six)
        for record, (bound, count), (verdict, attempts) in zip(records, four, six):
            assert bound <= 30 and count == EXACT_ATTEMPTS
            assert verdict == 1
            record[mode] = {"four_bound": bound, "six_30_attempts": attempts}
    return records


def eye_records(binary):
    eyes, _, _ = read_eyes()
    panels = replay.physical_panels(PHYSICAL_PATH)
    bodies = [eyes[name][1:] for name in NAMES]
    reference = [panels[name][2:] for name in NAMES]
    records, forward_shapes, replay_shapes = [], [], []
    for name, steps in SCHEDULES.items():
        for phase in range(len(steps)):
            main = residue_sets(bodies, steps, phase)
            independent = replay_sets(reference, steps, phase)
            assert main == independent
            labels = strongest_six(main)
            assert labels == strongest_six(independent)
            forward_shapes.append([main[x] for x in labels])
            replay_shapes.append([independent[x] for x in labels])
            records.append({
                "schedule": name, "phase": phase, "labels_in_proof": labels,
                "negative_clock_supports": [sorted(main[x]) for x in labels],
            })
    forward = execute(binary, "union", [(MODULUS, -1, s[:4]) for s in forward_shapes])
    independent = execute(binary, "absence", [(MODULUS, -1, s[:4]) for s in replay_shapes])
    jobs = []
    for i, (record, first, second) in enumerate(zip(records, forward, independent)):
        assert first == second and first[1] == EXACT_ATTEMPTS
        record["four_set_minimum"] = first[0]
        record["six_set"] = {}
        for target in TARGETS:
            if first[0] > target:
                record["six_set"][target] = {"status": "rejected_by_four_set_bound"}
            else:
                jobs.append((i, target))
    forward = execute(binary, "union", [(MODULUS, k, forward_shapes[i]) for i, k in jobs])
    independent = execute(binary, "absence", [(MODULUS, k, replay_shapes[i]) for i, k in jobs])
    for (i, k), (f, f_attempts), (r, r_attempts) in zip(jobs, forward, independent):
        assert f == r or 2 in (f, r), (records[i], k, f, r)
        records[i]["six_set"][k] = {
            "status": STATE[f] if f == r else "capped",
            "union": {"status": STATE[f], "attempts": f_attempts},
            "absence": {"status": STATE[r], "attempts": r_attempts},
        }
    return records


def main():
    start = time.perf_counter()
    binary = build()
    rng = random.Random(PLANT_SEED)
    tiny = exhaustive_controls(binary, rng)
    plants = planted_controls(binary, rng)
    results = eye_records(binary)
    counts = {
        target: dict(sorted(
            (status, sum(row["six_set"][target]["status"] == status for row in results))
            for status in {row["six_set"][target]["status"] for row in results}
        ))
        for target in TARGETS
    }
    receipt = {
        "command": "python3 -B scripts/work/W066/unknown_chart.py",
        "targets": TARGETS, "positive_seed": PLANT_SEED, "positive_packets": plants,
        "tiny_controls": tiny, "eye_phases": len(results), "eye_results": results,
        "attempt_cap_per_threshold_per_implementation": OFFSET_CAP,
        "four_set_exact_assignments_per_phase_per_implementation": EXACT_ATTEMPTS,
        "status_counts": counts, "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "unknown_chart.json", receipt)
    print(f"Four-set minima: {min(row['four_set_minimum'] for row in results)}–"
          f"{max(row['four_set_minimum'] for row in results)}")
    print(f"Status by bound: {counts}")


if __name__ == "__main__":
    main()
