"""Measure opened archive pools. These oracle statistics never enter the solver."""
from pathlib import Path
from collections import Counter
from statistics import median

from ag1539_grade import complete_lines
from bg1535_run import verify_certificate
from me1566_inputs import ARCHIVED_POOLS, GEO
from me1566_runtime import OUT, checkpoint, read, verify
from me1566_worker import local_case


def coordinate_set(windows):
    return {(body, offset + delta) for window in windows
            for body, offset in ((window["i"], window["s"]), (window["j"], window["t"]))
            for delta in range(window["n"])}


def diagnose(label, spec, pool, windows):
    case = local_case(verify(spec["packet"])["path"])
    truth = read(verify(spec["answer"])["path"])["plaintext"]
    records = list(complete_lines(Path(verify(pool)["path"])))
    assert records
    hidden = [(b, t) for b, row in enumerate(case.crib) for t, name in enumerate(row) if name is None]
    near = {(b, t) for b, row in enumerate(case.crib) for t, name in enumerate(row)
            if name is None and t < row.index(None) + 16}
    by_text = {}
    distances = []

    for record in records:
        verify_certificate(case, record)
        key = record["witness"]
        text = tuple(map(tuple, key["plaintext"]))
        key_id = (tuple(key["q"]), tuple(map(tuple, key["T"])))
        by_text.setdefault(text, set()).add(key_id)

    for text in by_text:
        differences = {(b, t) for b, row in enumerate(truth) for t, name in enumerate(row)
                       if name != text[b][t]}
        assert differences <= set(hidden)
        distances.append((len(differences), len(differences & windows), len(differences & near), differences, text))
    distances.sort(key=lambda row: row[:3])
    closest = [row for row in distances if row[0] == distances[0][0]]
    letters = {cell: Counter(text[cell[0]][cell[1]] for text in by_text) for cell in hidden}
    wrong = {cell for cell, values in letters.items() if truth[cell[0]][cell[1]] not in values}
    unanimous_wrong = {cell for cell in wrong if len(letters[cell]) == 1}
    ever_wrong = {cell for cell, values in letters.items()
                  if len(values) > 1 or truth[cell[0]][cell[1]] not in values}
    best = closest[0]
    per_coord = [dict(body=b + 1, position=t + 1, after_known=t - case.crib[b].index(None) + 1,
                      planted_name=truth[b][t], pool_names=dict(letters[b, t]),
                      copy_window=(b, t) in windows, in_closest=(b, t) in best[3])
                 for b, t in sorted(ever_wrong)]
    best_hist = Counter(truth[b][t] for b, t in best[3])
    unanimous_hist = Counter(truth[b][t] for b, t in unanimous_wrong)
    return dict(label=label, certificates=len(records), exact_message_replays=9 * len(records),
                distinct_texts=len(by_text), keys_per_text_histogram=dict(Counter(map(len, by_text.values()))),
                hidden_sites=len(hidden), hidden_inside_windows=len(set(hidden) & windows),
                hidden_near_cut=len(near), min_distance=best[0],
                median_distance=median(row[0] for row in distances),
                closest_text_count=len(closest), closest_copy_window_range=[min(x[1] for x in closest),
                                                                          max(x[1] for x in closest)],
                closest_near_cut_range=[min(x[2] for x in closest), max(x[2] for x in closest)],
                median_inside_windows=median(row[1] for row in distances),
                median_first16_hidden=median(row[2] for row in distances),
                closest_planted_name_histogram=dict(sorted(best_hist.items())),
                variable_hidden_sites=sum(len(values) > 1 for values in letters.values()),
                hidden_sites_with_any_wrong_candidate=len(ever_wrong),
                hidden_sites_missing_planted_letter=len(wrong), unanimously_wrong=len(unanimous_wrong),
                unanimously_wrong_in_windows=len(unanimous_wrong & windows),
                unanimously_wrong_first16=len(unanimous_wrong & near),
                unanimous_wrong_planted_name_histogram=dict(sorted(unanimous_hist.items())),
                per_coordinate=per_coord)


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    inputs = read(OUT / "INPUTS.json")
    windows = coordinate_set(read(GEO)["S3"]["windows"])
    rows = {label: diagnose(label, inputs["cases"][label[:3]], inputs["pools"][label], windows)
            for label in ARCHIVED_POOLS}
    checkpoint("STAGE1", status="COMPLETE", rows=rows, coordinate_index="one-based body and position",
               hidden_letter_encoding="native puzzle alphabet IDs 0–26",
               windows="published 1554-generator copy window endpoints",
               near_cut="first 16 hidden positions per message", oracle_used_by_solver=False)
