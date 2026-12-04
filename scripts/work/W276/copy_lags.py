"""Stress the frozen 17/34 scores with copies at three fixed displacements."""

import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from model import BOOK, BULK, LENGTHS, RESULTS, WIDTH, WINDOW_CAP, Capped
from model import chart_rows, draw_windows, schedules, source_runes, true_period
from panel import encode, non_double, seeded, sha256
from histogram import erase_clock
from distinct import local_score
from rotation import transfer_score
from score import additive_certificate, encoded, known_source_fold, phase_contrast
from transfer_run import dump, read, save

NAMESPACE = "W276|lag|hold"
LAGS = (17, 34, 51)
LAYOUTS = 256
ARMS = ("independent", *(f"lag{lag}" for lag in LAGS))
KINDS = ("dose0", "dose4", "dose8", "stationary", "histogram")


def copy_at(bodies, order, start, lag):
    result = [list(body) for body in bodies]
    receivers = order[2:] + order[1:2]
    for donor, receiver in zip(order[1:], receivers):
        result[receiver][start + lag:start + lag + WIDTH] = bodies[donor][start:start + WIDTH]
    return result


def plant(runes, index):
    shifts, phases, delta = schedules(NAMESPACE, index, doses=(0, 4, 8))
    charts = {kind: chart_rows(rows) for kind, rows in shifts.items()}
    pool = range(17, 34) if index % 24 < 12 else range(34, 51)
    sources, windows = draw_windows(runes, NAMESPACE, index, charts, pool, "last_third")
    clean = {kind: [encode(source, chart) for source in sources] for kind, chart in charts.items()}
    try:
        erased = erase_clock({"clean": clean["dose0"], "index": index, "period": 17, "copies": []}, NAMESPACE)
    except RuntimeError as error:
        raise Capped(str(error)) from error
    clean["histogram"] = erased["clean"]

    rng = seeded(NAMESPACE, index, "layout")
    for attempt in range(1, WINDOW_CAP + 1):
        order = rng.sample(range(len(LENGTHS)), len(LENGTHS))
        start = rng.randrange(min(LENGTHS) - max(LAGS) - WIDTH + 1)
        text_by_arm, packets = {"independent": sources}, {"independent": clean}
        for lag in LAGS:
            name = f"lag{lag}"
            copied = copy_at(sources, order, start, lag)
            packets[name] = {kind: [encode(source, chart) for source in copied] for kind, chart in charts.items()}
            packets[name]["histogram"] = copy_at(clean["histogram"], order, start, lag)
            if not all(non_double(body) for packet in packets[name].values() for body in packet):
                break
            text_by_arm[name] = copied
        if len(text_by_arm) == len(ARMS):
            break
    else:
        raise Capped(f"lag layout cap at {index}")

    return {
        "index": index, "windows": windows, "source_portion": "last_third",
        "shifts": shifts, "phase_order": phases, "delta": delta,
        "fundamentals": {kind: true_period(rows) for kind, rows in shifts.items()},
        "histogram_attempts": erased["attempts"], "order": order, "start": start, "layout_attempts": attempt,
        "copy_lags": LAGS,
        "packets": {kind: {arm: packets[arm][kind] for arm in ARMS} for kind in KINDS},
    }, text_by_arm


def direct_contribution(packet, origins):
    groups = [[defaultdict(Counter) for _ in range(34)] for _ in range(2)]
    exposure = [[0] * 34 for _ in range(2)]
    for b, (sequence, origin) in enumerate(zip(packet, origins)):
        split = int(b >= 6)
        for t, (label, original_cell) in enumerate(zip(sequence, origin)):
            r = t % 34
            groups[split][r][original_cell][label] += 1
            exposure[split][r] += 1

    total, same_half, opposite_half = Fraction(), 0, 0
    for r in range(17):
        for train in (r, r + 17):
            for held in (r, r + 17):
                a, b = groups[0][train], groups[1][held]
                hits = sum(sum(count * b[origin][label] for label, count in a[origin].items())
                           for origin in a.keys() & b.keys())
                same = train == held
                same_half += hits if same else 0
                opposite_half += 0 if same else hits
                total += Fraction(hits if same else -hits, exposure[0][train] * exposure[1][held])
    return total / 17, same_half, opposite_half


def main():
    started = time.perf_counter()
    scripts = Path(__file__).resolve().parent
    paths = (BOOK, BULK / "copy_lags_protocol.md", RESULTS / "transfer_calibration.json",
             RESULTS / "distinct_calibration.json", scripts / "model.py", scripts / "score.py",
             scripts / "rotation.py", scripts / "distinct.py", scripts / "copy_lags.py")
    hashes = {path.name: sha256(path) for path in paths}
    transfer = read(RESULTS / "transfer_calibration.json")["cutoffs"]
    distinct = read(RESULTS / "distinct_calibration.json")["cutoff"]
    cutoffs = {"common_rotation": Fraction(*transfer["rotation"]), "phase_specific": Fraction(*distinct),
               "phase": Fraction(*transfer["phase"])}
    stats = defaultdict(Counter)
    direct_sums = defaultdict(Fraction)
    phase_sums = defaultdict(Fraction)
    identity = [[(b, t) for t in range(length)] for b, length in enumerate(LENGTHS)]
    caps = []
    runes = source_runes()
    bulk = BULK / "copy_lags_hold.jsonl"
    rows_path = BULK / "copy_lags_cases.jsonl"
    with bulk.open("x", encoding="utf-8") as plants, rows_path.open("x", encoding="utf-8") as rows:
        for index in range(LAYOUTS):
            try:
                case, sources = plant(runes, index)
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            dump(plants, case)
            origins = {"independent": identity, **{
                f"lag{lag}": copy_at(identity, case["order"], case["start"], lag) for lag in LAGS
            }}
            for kind, arms in case["packets"].items():
                for arm, packet in arms.items():
                    shared, offset, phases = transfer_score(packet)
                    local, choices = local_score(packet)
                    phase, _ = phase_contrast(packet)
                    direct, same, opposite = direct_contribution(packet, origins[arm])
                    values = {"common_rotation": shared, "phase_specific": local, "phase": phase}
                    calls = {name: score > cutoffs[name] for name, score in values.items()}
                    row = {"index": index, "kind": kind, "arm": arm, "calls": calls,
                           "scores": {name: encoded(value) for name, value in values.items()},
                           "shared_choice": [offset, phases], "choices": choices, "direct": encoded(direct),
                           "same_half_direct_hits": same, "opposite_half_direct_hits": opposite}
                    group = f"{kind}/{arm}"
                    stats[group].update(calls)
                    stats[group]["n"] += 1
                    stats[group]["same_half_direct_hits"] += same
                    stats[group]["opposite_half_direct_hits"] += opposite
                    direct_sums[group] += direct
                    phase_sums[group] += phase
                    if kind.startswith("dose"):
                        source = sources[arm]
                        row["additive_fold"] = additive_certificate(source, packet)
                        row["permutation_fold"] = known_source_fold(source, list(map(tuple, packet)))
                        stats[group]["legal_additive"] += row["additive_fold"]["minimum_errors"] == 0
                        stats[group]["legal_permutation"] += "period_17_chart" in row["permutation_fold"]
                    dump(rows, row)

    qualification = {arm: all(stats[f"{kind}/{arm}"]["n"] == LAYOUTS and (
            stats[f"{kind}/{arm}"]["common_rotation"] >= 192 if kind in ("dose4", "dose8")
            else stats[f"{kind}/{arm}"]["common_rotation"] <= 21
        ) for kind in KINDS) for arm in ARMS}
    save(RESULTS / "copy_lags_holdout.json", {
        "namespace": NAMESPACE, "caps": caps, "cutoffs": {k: encoded(v) for k, v in cutoffs.items()},
        "bulk_sha256": sha256(bulk), "cases_sha256": sha256(rows_path), "inputs_sha256": hashes,
        "qualification": qualification, "summary": stats,
        "mean_direct": {group: encoded(total / stats[group]["n"]) for group, total in direct_sums.items()},
        "mean_phase": {group: encoded(total / stats[group]["n"]) for group, total in phase_sums.items()},
        "seconds": time.perf_counter() - started,
    })
    print(qualification, flush=True)


if __name__ == "__main__":
    main()
