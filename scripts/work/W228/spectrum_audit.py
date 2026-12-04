"""Reconstruct B's pair matrices and check the eigenvectors with direct LAPACK SVD."""

from collections import Counter, defaultdict
from ctypes import CDLL, POINTER, byref, c_char, c_double, c_int
from fractions import Fraction
from math import fsum, sqrt
from pathlib import Path
import json
import time

from dose_audit import audit_residue, fit_counts
from replay import (
    BULK, MENUS, RESULTS, ROOT, audit_anchors, audit_encryption, context_vectors, corpus,
    max_score, read, replay_accuracy, sha, utc,
)

LAPACK = CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
SVD = LAPACK.dgesvd_
INT = POINTER(c_int)
DOUBLE = POINTER(c_double)
SVD.argtypes = (
    POINTER(c_char), POINTER(c_char), INT, INT, DOUBLE, INT, DOUBLE, DOUBLE,
    INT, DOUBLE, INT, DOUBLE, INT, INT,
)
SVD.restype = None


def independent_svd(matrix):
    m, n = len(matrix), len(matrix[0])
    rank = min(m, n)
    columns = (c_double * (m * n))(*(value for col in zip(*matrix) for value in col))
    left = (c_double * (m * rank))()
    sing = (c_double * rank)()
    right = (c_double * 1)()
    job_left, job_right = c_char(b"S"), c_char(b"N")
    rows, cols, one, status = c_int(m), c_int(n), c_int(1), c_int()
    query = c_int(-1)
    query_output = (c_double * 1)()
    fixed = (byref(job_left), byref(job_right), byref(rows), byref(cols), columns,
             byref(rows), sing, left, byref(rows), right, byref(one))
    SVD(*fixed, query_output, byref(query), byref(status))
    assert status.value == 0
    size = int(query_output[0])
    work = (c_double * size)()
    SVD(*fixed, work, byref(c_int(size)), byref(status))
    assert status.value == 0
    return list(sing), list(left[:m])


def algebra_case(rows, record, compare):
    labels = sorted(rows)
    if len(labels) <= 1:
        assert record == {"state": "too few rows"}
        return dict.fromkeys(labels, 0), 0.0, False
    vector = record["vector"]
    assert abs(fsum(v * v for v in vector) - 1) <= 1e-10
    assert len(labels) == len(vector)
    active = [j for j in range(83) if any(row[j] for row in rows.values())]
    marg_row = {label: sum(rows[label]) for label in labels}
    marg_col = {j: sum(row[j] for row in rows.values()) for j in active}
    count = sum(marg_col.values())
    independent = []
    for label in labels:
        a = marg_row[label]
        independent.append([
            (rows[label][j] / count - (a / count) * (marg_col[j] / count)) /
            (sqrt((a + 3) / count) * sqrt((marg_col[j] + 3) / count))
            for j in active
        ])
    av = [fsum(x * y for x, y in zip(column, vector)) for column in zip(*independent)]
    lambda_u = [fsum(x * y for x, y in zip(row, av)) for row in independent]
    residual = sqrt(fsum((value - record["top"] * v) ** 2 for value, v in zip(lambda_u, vector)))
    assert abs(residual - record["residual"]) <= 1e-10 and residual <= 1e-10 * max(1.0, record["top"])
    assert record["state"] == (
        "degenerate" if record["top"] <= 0 or record["gap"] <= 1e-10 * max(1.0, record["top"]) else "split"
    )
    if compare:
        singular, lead = independent_svd(independent)
        top = singular[0] ** 2
        second = singular[1] ** 2 if len(singular) > 1 else 0
        assert abs(top - record["top"]) <= 1e-10 and abs(top - second - record["gap"]) <= 1e-10
        if record["state"] == "split":
            assert abs(fsum(a * b for a, b in zip(vector, lead))) >= 1 - 1e-8
    if record["state"] == "degenerate":
        return dict.fromkeys(labels, 0), residual, compare
    by_magnitude = sorted((abs(component), i) for i, component in enumerate(vector))
    largest = by_magnitude[-1][0]
    pivot = min(i for size, i in by_magnitude if largest - size <= 1e-12)
    assert vector[pivot] >= 0
    return dict(zip(labels, (int(x > 1e-12) for x in vector))), residual, compare


def verify_spectral(packet, period, fit, compare):
    first, second = packet["split"]
    bodies = packet["bodies"]
    past = context_vectors(bodies[:first], period, False)
    future = context_vectors(bodies[first:second], period, True)
    svds = 0
    worst = 0.0
    for phase, info in enumerate(fit["phases"]):
        (left, err1, tested1), (right, err2, tested2) = [
            algebra_case(view[phase], record, compare)
            for view, record in zip((past, future), info["algebra"])
        ]
        svds += int(tested1) + int(tested2)
        worst = max(worst, err1, err2)
        tally = Counter(left[glyph] ^ right[glyph] for glyph in left.keys() & right.keys())
        sign = int(tally[1] > tally[0])
        assert info["align"] == sign
        anchor = packet["anchors"][str(period)][phase]
        orient = int(anchor is not None and left[anchor] == 0)
        assert info["signed"] == (anchor is not None)
        assert info["incoming"] == [[glyph, left[glyph] ^ orient] for glyph in sorted(left)]
        assert info["outgoing"] == [[glyph, right[glyph] ^ orient ^ sign] for glyph in sorted(right)]
    return svds, worst


def run():
    began, clock = utc(), time.perf_counter()
    fixed = read(RESULTS / "SPECTRAL_CUTOFF.json")["cutoffs"]
    final = read(RESULTS / "SPECTRAL_BLIND.json")
    tallies = Counter()
    residual = 0.0
    development = defaultdict(list)
    names = []
    for split in ("development", "blind"):
        names.extend(read(RESULTS / f"SPECTRAL_{split.upper()}_SEAL.json")["generation"]["runes"])
    texts = {
        label: corpus(ROOT / f"data/reference_texts/kalevala_{language}_pg{number}.txt", label, names)
        for label, language, number in (("EN", "english", 5186), ("FI", "finnish", 7000))
    }
    for split in ("development", "blind"):
        seal = read(RESULTS / f"SPECTRAL_{split.upper()}_SEAL.json")
        for filename, digest in seal["predictors"].items():
            assert sha(Path(__file__).parent / filename) == digest
        hashes = {**seal["generation"], "predictions": seal["predictions"]}
        data = {}
        for field in ("inputs", "answers", "predictions"):
            path = BULK / f"spectrum_{split}_{field}.json"
            assert sha(path) == hashes[field]
            data[field] = read(path)
        matches = defaultdict(dict)
        for key, settings in data["inputs"].items():
            answer, predicted = (data[field][key] for field in ("answers", "predictions"))
            lang, arm, base, number = (answer[item] for item in ("language", "arm", "period", "trio"))
            if settings is not None:
                matches[lang, base, number][arm] = (settings, answer)
                tallies[f"{split}_replayed_letters"] += audit_encryption(
                    settings["16"], {**answer, "source": answer["source"][:99], "bodies": answer["bodies"][:99]},
                    texts[lang],
                )
            for model, by_dose in fixed.items():
                for size, cut in by_dose.items():
                    if settings is None:
                        assert predicted is None and "issue" in answer
                        if split == "development" and arm != "phase":
                            development[model, size, f"{lang}_{arm}"].append("-1")
                        elif split == "blind":
                            assert final["cases"][model][size][key]["issue"] == answer["issue"]
                        continue
                    test = settings[size]
                    a, b = test["split"]
                    assert test["bodies"] == settings["16"]["bodies"][:a] + settings["16"]["bodies"][48:48 + a] + settings["16"]["bodies"][96:]
                    true_source = answer["source"][:a] + answer["source"][48:48 + a] + answer["source"][96:99]
                    graded_truth = {**answer, "source": true_source}
                    audit_anchors(test, graded_truth)
                    fits = predicted[model][size]
                    for period, fit in fits.items():
                        fit_counts(test, int(period), fit)
                        tallies[f"{split}_score_replays"] += 1
                        if model == "spectral":
                            svds, error = verify_spectral(test, int(period), fit, split == "blind" and number <= 2)
                            tallies["direct_svd"] += svds
                            tallies["spectral_views"] += 2 * len(fit["phases"])
                            residual = max(residual, error)
                    maximum, winners = max_score(fits)
                    if split == "development" and arm != "phase":
                        development[model, size, f"{lang}_{arm}"].append(str(maximum) if maximum is not None else "-1")
                    if split == "blind":
                        at_period = fits[str(base)]
                        result = final["cases"][model][size][key]
                        ba = replay_accuracy(test, graded_truth, at_period)
                        assert result["ba"] == (ba["mean"] if ba else None)
                        assert result["winners"] == winners
                        flag = (len(winners) == 1 and fits[str(winners[0])]["eligible"] >= 12 and
                                maximum > Fraction(cut["strict_cutoff"]))
                        credit = (arm == "phase" and winners == [base] and at_period["eligible"] >= 12 and
                                  ba is not None and Fraction(ba["mean"]) >= Fraction(7, 10))
                        assert result["flag"] == flag and result["credit"] == credit
        for match in matches.values():
            phase_settings, phase = match["phase"]
            residue_settings, residue = match["residue"]
            _, history = match["history"]
            audit_residue(phase_settings, residue_settings, phase, residue, history)
            tallies[f"{split}_matched_groups"] += 1
    for model, by_dose in fixed.items():
        for size, cut in by_dose.items():
            assert all(values == development[model, size, group] for group, values in cut["groups"].items())
            assert max(sorted(map(Fraction, data))[-2] for data in cut["groups"].values()) == Fraction(cut["strict_cutoff"])
    receipt = {"start_utc": began, "end_utc": utc(), "seconds": time.perf_counter() - clock,
               "independent_script_sha256": sha(Path(__file__)), "counts": dict(tallies),
               "max_eigenvector_residual": residual}
    with (RESULTS / "SPECTRAL_REPLAY.json").open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    print(receipt, flush=True)


if __name__ == "__main__":
    run()
