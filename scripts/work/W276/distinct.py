"""Test phase-specific rotations on matched common- and distinct-shift plants."""

import argparse
import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from model import BOOK, BULK, LABELS, RESULTS, Capped, chart_rows, copy_sources, draw_cycle, draw_windows
from model import schedules, source_runes, true_period
from panel import encode, seeded, sha256
from histogram import erase_clock
from rotation import half_pairs, transfer_score
from score import additive_certificate, encoded, known_source_fold, phase_contrast
from transfer_run import NULL_GROUPS, dump, read, save

NAMESPACE = "W276|distinct|hold"
LAYOUTS = 96
DOSES = (4, 8)


def local_score(packet, half=17, labels=83, split=6, budget=4):
    train = half_pairs(packet[:split], half, labels)
    held = half_pairs(packet[split:], half, labels)
    eligible = train.keys() & held.keys()
    if not eligible:
        return None, ()

    candidates = []
    for phase in eligible:
        counts, exposure = train[phase]
        peak = max(counts[1:])
        if peak > counts[0]:
            rotation = counts.index(peak, 1)
            candidates.append((-Fraction(peak - counts[0], exposure), phase, rotation))
    choices = tuple((phase, rotation) for _, phase, rotation in sorted(candidates)[:budget])
    score = Fraction()
    for phase, rotation in choices:
        counts, exposure = held[phase]
        score += Fraction(counts[rotation] - counts[0], exposure)
    return score / budget, choices


def make_distinct_case(runes, index):
    shifts, phases, delta = schedules(NAMESPACE, index, doses=(0, *DOSES))
    offsets = seeded(NAMESPACE, index, "distinct").sample(range(1, LABELS), max(DOSES))
    base = shifts["dose0"][:17]
    for dose in DOSES:
        other = base.copy()
        for phase, offset in zip(phases[:dose], offsets):
            other[phase] = (other[phase] + offset) % LABELS
        shifts[f"distinct{dose}"] = base + other
    charts = {kind: chart_rows(rows) for kind, rows in shifts.items()}
    pool = range(17, 34) if index % 24 < 12 else range(34, 51)
    sources, windows = draw_windows(runes, NAMESPACE, index, charts, pool, "last_third")
    clean = {kind: [encode(source, chart) for source in sources] for kind, chart in charts.items()}
    try:
        erased = erase_clock({"clean": clean["dose0"], "index": index, "period": 17, "copies": []}, NAMESPACE)
    except RuntimeError as error:
        raise Capped(str(error)) from error
    clean["histogram"] = erased["clean"]
    copied, order, start, attempt = draw_cycle(NAMESPACE, index, clean, charts)
    copied_sources = copy_sources(sources, order, start)
    assert all(list(map(tuple, copied[kind])) == [encode(source, chart) for source in copied_sources]
               for kind, chart in charts.items())
    return {
        "index": index, "windows": windows, "source_portion": "last_third",
        "shifts": shifts, "phase_order": phases, "delta": delta, "offsets": offsets,
        "fundamentals": {kind: true_period(rows) for kind, rows in shifts.items()},
        "histogram_attempts": erased["attempts"], "order": order, "start": start, "layout_attempts": attempt,
        "packets": {kind: {"independent": packet, "cycle": copied[kind]} for kind, packet in clean.items()},
    }, {"independent": sources, "cycle": copied_sources}


def freeze_hashes():
    scripts = Path(__file__).resolve().parent
    return {path.name: sha256(path) for path in (
        BOOK, BULK / "distinct_protocol.md", BULK / "transfer_cal.jsonl", RESULTS / "transfer_calibration.json",
        scripts / "model.py", scripts / "score.py", scripts / "rotation.py", scripts / "distinct.py",
    )}


def calibrate():
    start = time.perf_counter()
    hashes = freeze_hashes()
    assert hashes["transfer_cal.jsonl"] == read(RESULTS / "transfer_calibration.json")["bulk_sha256"]
    banks = {group: [] for group in NULL_GROUPS}
    with (BULK / "transfer_cal.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            case = json.loads(line)
            for group in NULL_GROUPS:
                kind, arm = group.split("/")
                score, choices = local_score(case["packets"][kind][arm])
                banks[group].append({"index": case["index"], "score": encoded(score), "choices": choices})
    assert all(len(bank) == 120 for bank in banks.values())
    quantiles = {group: sorted(Fraction(*row["score"]) for row in bank)[116] for group, bank in banks.items()}
    cutoff = max(quantiles.values())
    save(RESULTS / "distinct_calibration.json", {
        "cutoff": encoded(cutoff), "quantiles": {group: encoded(value) for group, value in quantiles.items()},
        "banks": banks, "inputs_sha256": hashes, "seconds": time.perf_counter() - start,
    })
    print(f"Phase-specific cutoff {cutoff}", flush=True)


def evaluate():
    start = time.perf_counter()
    cal_path = RESULTS / "distinct_calibration.json"
    cal = read(cal_path)
    assert cal["inputs_sha256"] == freeze_hashes()
    a_cutoff = read(RESULTS / "transfer_calibration.json")["cutoffs"]
    cutoffs = {"phase_specific": Fraction(*cal["cutoff"]), "common_rotation": Fraction(*a_cutoff["rotation"]),
               "phase": Fraction(*a_cutoff["phase"])}
    runes = source_runes()
    stats = defaultdict(Counter)
    caps = []
    bulk = BULK / "distinct_hold.jsonl"
    rows_path = BULK / "distinct_cases.jsonl"
    with bulk.open("x", encoding="utf-8") as plants, rows_path.open("x", encoding="utf-8") as rows:
        for index in range(LAYOUTS):
            try:
                case, sources = make_distinct_case(runes, index)
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            dump(plants, case)
            for kind, arms in case["packets"].items():
                for arm, packet in arms.items():
                    local, choices = local_score(packet)
                    shared, offset, phases = transfer_score(packet)
                    phase, _ = phase_contrast(packet)
                    values = {"phase_specific": local, "common_rotation": shared, "phase": phase}
                    calls = {name: score > cutoffs[name] for name, score in values.items()}
                    row = {"index": index, "kind": kind, "arm": arm, "calls": calls,
                           "scores": {name: encoded(value) for name, value in values.items()},
                           "choices": choices, "shared_choice": [offset, phases]}
                    summary = stats[f"{kind}/{arm}"]
                    summary["n"] += 1
                    summary.update({name: int(call) for name, call in calls.items()})
                    summary["local_only"] += calls["phase_specific"] and not calls["common_rotation"]
                    summary["common_only"] += calls["common_rotation"] and not calls["phase_specific"]
                    if kind in case["shifts"] and kind != "stationary":
                        source = sources[arm]
                        row["additive_fold"] = additive_certificate(source, packet)
                        row["permutation_fold"] = known_source_fold(source, list(map(tuple, packet)))
                        summary["legal_additive"] += row["additive_fold"]["minimum_errors"] == 0
                        summary["legal_permutation"] += "period_17_chart" in row["permutation_fold"]
                        key = case["shifts"][kind]
                        truth = {r: (key[r + 17] - key[r]) % LABELS for r in range(17) if key[r] != key[r + 17]}
                        if truth:
                            exact_phase_offsets = sum(truth.get(r) == d for r, d in choices)
                            row["exact_phase_offsets"] = exact_phase_offsets
                            summary["exact_phase_offsets"] += exact_phase_offsets
                            summary["all_four_exact"] += exact_phase_offsets == 4
                    dump(rows, row)

    qualification = {method: {
        law: all(stats[group]["n"] == 96 and stats[group][method] <= 8 for group in NULL_GROUPS)
        and all(stats[f"{law}{dose}/{arm}"]["n"] == 96 and stats[f"{law}{dose}/{arm}"][method] >= 72
                for dose in DOSES for arm in ("independent", "cycle"))
        for law in ("dose", "distinct")
    } for method in cutoffs}
    save(RESULTS / "distinct_holdout.json", {
        "namespace": NAMESPACE, "bulk_sha256": sha256(bulk), "cases_sha256": sha256(rows_path),
        "calibration_sha256": sha256(cal_path), "caps": caps, "cutoffs": {k: encoded(v) for k, v in cutoffs.items()},
        "qualification": qualification, "summary": stats, "seconds": time.perf_counter() - start,
    })
    for group, summary in stats.items():
        print(group, dict(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "holdout"))
    {"calibration": calibrate, "holdout": evaluate}[parser.parse_args().stage]()
