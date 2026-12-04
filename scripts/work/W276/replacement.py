"""Test a common literal second-half shift under the locked detectors."""

import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from model import BOOK, BULK, LABELS, RESULTS, Capped, chart_rows, copy_sources, draw_cycle, draw_windows
from model import schedules, source_runes, true_period
from distinct import local_score
from histogram import erase_clock
from panel import encode, seeded, sha256
from rotation import transfer_score
from score import additive_certificate, encoded, known_source_fold, phase_contrast
from transfer_run import NULL_GROUPS, dump, read, save

NAMESPACE = "W276|replacement|hold"
LAYOUTS = 96


def make_case(runes, index):
    shifts, _, _ = schedules(NAMESPACE, index, doses=(0,))
    base = shifts["dose0"][:17]
    replacement = seeded(NAMESPACE, index, "literal").randrange(1, LABELS)
    eligible = [r for r, value in enumerate(base) if value != replacement]
    if len(eligible) < 8:
        raise Capped(f"fewer than eight replacement phases at {index}")
    phases = seeded(NAMESPACE, index, "eligible").sample(eligible, len(eligible))
    for dose in (1, 2, 4, 8):
        changed = set(phases[:dose])
        shifts[f"dose{dose}"] = base + [replacement if r in changed else value for r, value in enumerate(base)]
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
    return {
        "index": index, "windows": windows, "source_portion": "last_third", "shifts": shifts,
        "phase_order": phases, "replacement": replacement,
        "fundamentals": {kind: true_period(rows) for kind, rows in shifts.items()},
        "histogram_attempts": erased["attempts"], "order": order, "start": start, "layout_attempts": attempt,
        "packets": {kind: {"independent": packet, "cycle": copied[kind]} for kind, packet in clean.items()},
    }, {"independent": sources, "cycle": copy_sources(sources, order, start)}


def main():
    begun = time.perf_counter()
    original = RESULTS / "calibration.json"
    shared = RESULTS / "transfer_calibration.json"
    local = RESULTS / "distinct_calibration.json"
    here = Path(__file__).resolve().parent
    hashes = {path.name: sha256(path) for path in (
        BOOK, original, shared, local, BULK / "replacement_protocol.md",
        *(here / name for name in ("replacement.py", "model.py", "distinct.py", "rotation.py", "score.py")),
    )}
    cutoffs = {"phase": Fraction(*read(original)["cutoffs"]["phase"]),
               "common_rotation": Fraction(*read(shared)["cutoffs"]["rotation"]),
               "phase_specific": Fraction(*read(local)["cutoff"])}
    runes = source_runes()
    summaries = defaultdict(Counter)
    caps = []
    bulk = BULK / "replacement_hold.jsonl"
    path = BULK / "replacement_cases.jsonl"
    with bulk.open("x", encoding="utf-8") as plants, path.open("x", encoding="utf-8") as rows:
        for index in range(LAYOUTS):
            try:
                case, sources = make_case(runes, index)
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            dump(plants, case)
            for kind, arms in case["packets"].items():
                for arm, packet in arms.items():
                    phase, _ = phase_contrast(packet)
                    common, _, _ = transfer_score(packet)
                    specific, _ = local_score(packet)
                    values = {"phase": phase, "common_rotation": common, "phase_specific": specific}
                    calls = {name: score > cutoffs[name] for name, score in values.items()}
                    stats = summaries[f"{kind}/{arm}"]
                    stats["n"] += 1
                    stats.update({name: int(call) for name, call in calls.items()})
                    row = {"index": index, "kind": kind, "arm": arm, "calls": calls,
                           "scores": {name: encoded(value) for name, value in values.items()}}
                    if kind.startswith("dose"):
                        source = sources[arm]
                        row["additive_fold"] = additive_certificate(source, packet)
                        row["permutation_fold"] = known_source_fold(source, list(map(tuple, packet)))
                        stats["exact_fold_additive"] += row["additive_fold"]["minimum_errors"] == 0
                        stats["exact_fold_permutation"] += "period_17_chart" in row["permutation_fold"]
                    dump(rows, row)

    qualification = {method: all(summaries[group]["n"] == LAYOUTS and summaries[group][method] <= 8
                                 for group in NULL_GROUPS) and all(
        summaries[f"dose{dose}/{arm}"]["n"] == LAYOUTS and summaries[f"dose{dose}/{arm}"][method] >= 72
        for dose in (4, 8) for arm in ("independent", "cycle")
    ) for method in ("phase", "phase_specific")}
    save(RESULTS / "replacement_holdout.json", {
        "namespace": NAMESPACE, "caps": caps, "cutoffs": {k: encoded(v) for k, v in cutoffs.items()},
        "qualification": qualification, "summary": summaries, "inputs_sha256": hashes,
        "bulk_sha256": sha256(bulk), "cases_sha256": sha256(path), "seconds": time.perf_counter() - begun,
    })
    print(f"Literal replacement qualification {qualification}; caps {len(caps)}", flush=True)


if __name__ == "__main__":
    main()
