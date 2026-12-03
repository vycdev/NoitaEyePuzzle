"""Paired synthetic dose grid for W195's panel-stable chart null."""

import argparse
import time

from screen import GLYPH_BANK, MENU, REPS, SEED, decision, grade_truth, plant, read_eye
from screen import rng_for, select, shuffled_counts, write_receipt


GROUPS = (
    ("rotated", .25), ("rotated", .5), ("rotated", .75), ("rotated", 1.),
    ("rotated", 1.25), ("rotated", 1.5),
    ("independent", .5), ("independent", 1.), ("independent", 1.5), ("arbitrary", 1.),
)
PER_GROUP = 48


def main(cpu_cap):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    predecessors, words = read_eye()
    tapes = tuple(GLYPH_BANK[word] for word in words)
    cases = []
    for case in range(PER_GROUP * len(GROUPS)):
        if time.process_time() - cpu0 > cpu_cap:
            break
        law, exponent = GROUPS[case // PER_GROUP]
        stage = {"rotated": 7, "independent": 8, "arbitrary": 9}[law]
        panels, truth = plant(tapes, predecessors, exponent, law == "rotated",
                              rng_for(stage, case), arbitrary=law == "arbitrary")
        controls = shuffled_counts(panels, rng_for(10, case), global_charts=True)
        row = {"case": case, "law": law, "exponent": exponent}
        for label, posterior in (("primary", False), ("posterior", True)):
            selected = select(panels[None, :, :], capture_ties=True, posterior=posterior)[0]
            reference = select(controls, posterior=posterior)
            row[label] = {
                "selected": selected, "decision": decision(selected, reference),
                "truth_grade": grade_truth(selected, truth),
            }
        cases.append(row)
        if (case + 1) % PER_GROUP == 0:
            print(f"{case + 1}/{PER_GROUP * len(GROUPS)} dose cases, "
                  f"{time.process_time() - cpu0:.1f} CPU seconds", flush=True)
            if case + 1 < PER_GROUP * len(GROUPS):
                write_results(cases, cpu_cap, cpu0, wall0)
    write_results(cases, cpu_cap, cpu0, wall0)


def write_results(cases, cpu_cap, cpu0, wall0):
    write_receipt("dose.json", {
        "seed": SEED, "menu": MENU, "control_count": REPS, "cases": cases,
        "cpu_cap": cpu_cap, "capped": len(cases) != PER_GROUP * len(GROUPS),
        "wall_seconds": time.perf_counter() - wall0, "cpu_seconds": time.process_time() - cpu0,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-cap", type=float, default=1125)
    main(parser.parse_args().cpu_cap)
