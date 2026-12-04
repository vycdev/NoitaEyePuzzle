"""W208 follow-up A: replicated order margins against two full nulls."""

import argparse
from fractions import Fraction
from itertools import groupby
from time import perf_counter

from geometry import csv_labels, load_geometry, write_receipt
from screen import ARMS, CAP, adjacent_distinct, panel_score, plants, run_packet, training_counts

PLANT_SEED = 2081010
LABEL_SEED = 2081020
ROW_SEED = 2081120
EYE_LABEL_SEED = 2081220
EYE_ROW_SEED = 2081320


def paired_runs(panel):
    up, down = panel.points
    available = sorted((y, x) for (x, y) in up if (x + 9, y + 1) in down)
    runs = []
    for y, row in groupby(available, key=lambda point: point[0]):
        previous = None
        for _, x in row:
            if previous is None or x != previous + 18:
                runs.append([])
            runs[-1].extend((up[x, y], down[x + 9, y + 1]))
            previous = x
    return tuple(tuple(run) for run in runs)


def rotate_tiles(labels, rings, rng, cap=CAP):
    original_words = [[labels[i] for i in ring] for ring in rings]
    candidate = labels.copy()
    for attempt in range(1, cap + 1):
        for ring, word in zip(rings, original_words):
            shift = 2 * rng.randrange(len(ring) // 2)
            for index, label in zip(ring, word[shift:] + word[:shift]):
                candidate[index] = label
        if adjacent_distinct(candidate):
            return candidate.copy(), attempt
    raise RuntimeError(f"No-double row rotation capped after {cap} attempts")


def phase_panel(panel, labels, setting, detail=False):
    order_range = range(setting // 6 * 6, setting // 6 * 6 + 6)
    grades = {chart: panel_score(panel, labels, chart, detail and chart == setting)
              for chart in order_range}
    current, excess = grades[setting]
    rival = max(other for chart, (_, other) in grades.items() if chart != setting)
    margin = max(Fraction(), excess - rival)
    current["local_margin"] = str(margin)
    current["qualifies"] = margin > 0
    if detail:
        current["all_orders"] = [
            {"setting": chart, "accepted_counts_axis_by_orientation": row["accepted_counts_axis_by_orientation"],
             "crossings": row["crossings"], "expected": row["expected"],
             "interior_starts": row["interior_starts"],
             "crossed_interior_starts": row["crossed_interior_starts"],
             "local_score": str(value)}
            for chart, (row, value) in grades.items()]
    return current, margin


def phase_score(panels, packet, detail=False):
    training = training_counts(panels, packet)
    setting = training.index(max(training))
    grade = [phase_panel(panel, labels, setting, detail)
             for panel, labels in zip(panels[6:], packet[6:])]
    rows, margins = zip(*grade)
    return setting, training, rows, sorted(margins)[-2]


def paired_screen(panels, packet, label_seed, row_seed, detail=False):
    bag = run_packet(panels, packet, label_seed, detail=detail, scorer=phase_score)
    rows = run_packet(panels, packet, row_seed, detail=detail, group_rule=paired_runs,
                      drawer=rotate_tiles, scorer=phase_score)
    for field in ("heldout", "setting", "statistic", "qualifying_heldout"):
        assert bag[field] == rows[field]
    return bag, rows


def compact(first, second):
    null_fields = ("null_seed", "inclusive_p", "null_ge_observed", "null_attempts_total",
                   "null_attempts_max", "null_role_movement_draws_per_panel", "passes", "moves")
    return {"setting": first["setting"], "training_counts": first["training_counts"],
            "statistic": first["statistic"],
            "margins": [row["local_margin"] for row in first["heldout"]],
            "crossings": [row["crossings"] for row in first["heldout"]],
            "grade": [{key: value for key, value in run.items() if key in null_fields}
                      for run in (first, second)],
            "passes": first["passes"] and second["passes"]}


def calibration(panels):
    cases = []
    for index, chart, phases, locations, packets in plants(panels, PLANT_SEED):
        arm_rows = {}
        for arm_index, (arm, packet) in enumerate(zip(ARMS, packets)):
            offset = 3 * index + arm_index
            arm_rows[arm] = compact(*paired_screen(panels, packet, LABEL_SEED + offset, ROW_SEED + offset))
        cases.append({"case": index, "true_chart": chart, "phases": phases,
                      "motif_counts": list(map(len, locations)), "arms": arm_rows})
        print(f"Case {index:02} " + " ".join(
            arm + "=" + "/".join(f"{grade['inclusive_p']:.4f}" for grade in row["grade"])
            for arm, row in arm_rows.items()), flush=True)
    passes = {name: sum(row["arms"][name]["passes"] for row in cases) for name in ARMS}
    separate = [{name: sum(row["arms"][name]["grade"][null]["passes"] for row in cases)
                 for name in ARMS} for null in range(2)]
    return {"passes": passes, "separate_passes": separate,
            "qualifies": passes[ARMS[0]] >= 18 and all(passes[name] <= 2 for name in ARMS[1:]),
            "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "eye"))
    stage = parser.parse_args().stage
    start = perf_counter()
    panels = load_geometry()
    if stage == "calibrate":
        receipt = calibration(panels)
    else:
        bag, rotated = paired_screen(panels, csv_labels(panels), EYE_LABEL_SEED, EYE_ROW_SEED, detail=True)
        receipt = {"label": bag, "rotate": rotated, "passes": bag["passes"] and rotated["passes"]}
    receipt["elapsed_seconds"] = perf_counter() - start
    write_receipt(f"phase_{stage}.json", receipt)
    print({"passes": receipt["passes"], "elapsed_seconds": receipt["elapsed_seconds"]})


if __name__ == "__main__":
    main()
