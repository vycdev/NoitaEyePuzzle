"""Replay plant paths and selected full null menus independently of screen.py."""

import argparse
import bisect
import json
import math
import time
from itertools import product

import numpy as np

from audit import EDGES, LOG, LOG_FACTORIAL, OUT, TERM, TOL, assert_gains, count_tables
from audit import inverse_permutations, literal_full_scores, literal_mapping, literal_predictive_gains
from audit import literal_winners, physical_words, training_counts


SETTINGS = tuple(product(range(28), repeat=3))
OMITTED = np.array([setting[2] for setting in SETTINGS])
PRIMARY_CASES = (0, 23, 24, 47, 48, 71, 72, 95)
DOSE_CASES = (0, 48, 96, 144, 192, 240, 288, 336, 384, 432)


def chart_indices():
    second = np.empty((len(SETTINGS), 28), dtype=np.int16)
    third = np.full((len(SETTINGS), 28), 83, dtype=np.int16)
    for i, setting in enumerate(SETTINGS):
        labels = literal_mapping(setting)
        for glyph in range(28, 56):
            second[i, labels[glyph]] = glyph
        for glyph in range(56, 83):
            third[i, labels[glyph]] = glyph
    return second, third


def draw_replay(tape, previous, probabilities, rng):
    downstream = np.ones(83)
    path_weights = []
    for bank in reversed(tape):
        row = probabilities[bank] * downstream
        path_weights.append(row)
        partition = math.fsum(row)
        downstream = (partition - row) / partition
    word = []
    for uniform, weights in zip(rng.random(len(tape)), reversed(path_weights), strict=True):
        legal_weights = weights.copy()
        legal_weights[previous] = 0
        cumulative = np.cumsum(legal_weights)
        previous = bisect.bisect_right(cumulative, cumulative[-1] * uniform)
        word.append(previous)
    return word


def replay_plant(full_words, exponent, law, case, stage):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([19520261203, stage, case])))
    truth = None
    if law == "independent":
        weights = np.concatenate([
            rng.permutation(np.arange(1, hi - lo + 1, dtype=float) ** -exponent)
            for lo, hi in zip(EDGES[:-1], EDGES[1:], strict=True)
        ])
    else:
        weights = rng.permutation(np.arange(1, 29, dtype=float) ** -exponent)
        if law == "rotated":
            truth = rng.integers(28, size=3).tolist()
            weights = weights[list(literal_mapping(truth))]
        else:
            absent = int(rng.integers(28))
            weights = np.concatenate((weights, rng.permutation(weights),
                                      rng.permutation([w for i, w in enumerate(weights) if i != absent])))
    probabilities = np.zeros((3, 83))
    for i, (low, high) in enumerate(zip(EDGES[:-1], EDGES[1:], strict=True)):
        probabilities[i, low:high] = weights[low:high] / math.fsum(weights[low:high])
    words = []
    for raw in full_words:
        tape = [bisect.bisect_right(EDGES, glyph) - 1 for glyph in raw[25:]]
        readout = draw_replay(tape, raw[24], probabilities, rng)
        assert all(low <= glyph < high for glyph, low, high in
                   zip(readout, (EDGES[b] for b in tape), (EDGES[b + 1] for b in tape), strict=True))
        assert all(a != b for a, b in zip(raw[24:25] + readout, readout))
        words.append(readout)
    return count_tables(words), truth


def direct_settings(packets, indices, posterior):
    """Direct bank-to-rank gathers with one explicit padded glyph."""
    second, third = indices
    logarithms = np.array(LOG)
    factorials = np.array(LOG_FACTORIAL)
    terms = factorials if posterior else np.array(TERM)
    results = []
    for start in range(0, len(packets), 8):
        train = packets[start:start + 8, :6, :].sum(axis=1, dtype=np.int16)
        padded = np.column_stack((train, np.zeros(len(train), dtype=np.int16)))
        pooled = train[:, None, :28] + padded[:, second] + padded[:, third]
        missing = pooled[:, np.arange(len(SETTINGS)), OMITTED]
        a = train[:, :56].sum(axis=1)[:, None]
        b = train[:, 56:].sum(axis=1)[:, None]
        sums = terms[pooled].sum(axis=-1)
        if posterior:
            sums += factorials[a - missing + 26] - factorials[a + 27]
            sums += factorials[27] - factorials[a + b - missing + 26]
        else:
            sums -= a * logarithms[a + b + 27]
            sums -= b * logarithms[a + b - missing + 26]
        chosen = np.argmax(sums >= sums.max(axis=1)[:, None] - TOL, axis=1)
        results.extend(SETTINGS[i] for i in chosen)
    return results


def reference_panels(panels, global_charts, stage, case):
    old_to_new = np.array(inverse_permutations(global_charts, stage, case))
    source = np.argsort(old_to_new, axis=-1)
    return np.take_along_axis(np.array(panels, dtype=np.int16)[None, :, :], source, axis=-1)


def replay_maxima(panels, known, posterior):
    train = training_counts(panels)
    scores = literal_full_scores(train, posterior)
    winners = literal_winners(train, scores, posterior)
    assert known["setting"] == list(winners[0])
    assert known["ties"] == [list(winner) for winner in winners]
    assert abs(scores[winners[0]] - known["train_log_likelihood"]) < TOL
    return assert_gains(panels, known, posterior)[0]


def replay_ranks(panels, reference, indices, record, posterior):
    settings = direct_settings(reference, indices, posterior)
    observed = math.fsum(literal_predictive_gains(panels, record["selected"]["setting"], posterior))
    scores = [math.fsum(literal_predictive_gains(packet.tolist(), setting, posterior))
              for packet, setting in zip(reference, settings, strict=True)]
    hits = sum(score >= observed - TOL for score in scores)
    assert hits == record["decision"]["upper_hits"]
    assert (1 + hits) / 400 == record["decision"]["tail"]
    assert np.allclose(np.quantile(scores, [0, .05, .5, .95, 1]),
                       record["decision"]["null_quantiles"], rtol=0, atol=TOL)
    return hits


def assert_truth(record, truth):
    known = record["truth_grade"]
    if truth is None:
        assert not known
        return
    assert known["truth"] == truth
    ties = record["selected"]["ties"]
    omissions = {setting[2] for setting in ties}
    maps = {literal_mapping(setting) for setting in ties}
    true_map = literal_mapping(truth)
    assert len(maps) == record["selected"]["tied_maps"]
    assert known["map_in_ties"] == (true_map in maps)
    assert known["unique_correct_map"] == (maps == {true_map})
    assert known["omission_in_ties"] == (truth[2] in omissions)
    assert known["unique_correct_omission"] == (omissions == {truth[2]})
    assert known["raw_offsets_ambiguous"] == (len({tuple(s[:2]) for s in ties}) > 1)


def check_decision(record):
    gain = math.fsum(record["selected"]["panel_gains"])
    assert abs(gain - record["selected"]["gain"]) < TOL
    rank = record["decision"]
    assert (rank["upper_hits"] + 1) / 400 == rank["tail"]
    assert rank["positive_panels"] == sum(g > TOL for g in record["selected"]["panel_gains"])
    assert rank["call"] == (gain > TOL and rank["positive_panels"] >= 2 and rank["tail"] <= .05)


def audit_calibration(full_words, indices):
    primary = json.loads((OUT / "plants.json").read_text())["cases"]
    chart = json.loads((OUT / "chart_plants.json").read_text())["cases"]
    ranks = []
    max_error = 0.
    for row, paired in zip(primary, chart, strict=True):
        case = row["case"]
        assert case == paired["case"] and row["selected"] == paired["selected"]
        law = "rotated" if row["shared"] else "independent"
        panels, truth = replay_plant(full_words, row["exponent"], law, case, 2 if row["shared"] else 3)
        for record in (row, paired):
            assert_truth(record, truth)
            check_decision(record)
        max_error = max(max_error, assert_gains(panels, row["selected"])[0])
        if truth is not None:
            supplied = literal_predictive_gains(panels, truth)
            error = max(abs(a - b) for a, b in zip(supplied, paired["supplied_panel_gains"], strict=True))
            assert error < TOL
            max_error = max(max_error, error)
        if case in PRIMARY_CASES:
            max_error = max(max_error, replay_maxima(panels, row["selected"], False))
            refs = [(reference_panels(panels, False, 4, case), row),
                    (reference_panels(panels, True, 6, case), paired)]
            ranks.append([case] + [replay_ranks(panels, ref, indices, record, False) for ref, record in refs])
    return {"ranks": ranks, "case_count": len(primary), "max_error": max_error}


def audit_dose(full_words, indices):
    cases = json.loads((OUT / "dose.json").read_text())["cases"]
    ranks = []
    max_error = 0.
    for row in cases:
        case = row["case"]
        law = row["law"]
        stage = {"rotated": 7, "independent": 8, "arbitrary": 9}[law]
        panels, truth = replay_plant(full_words, row["exponent"], law, case, stage)
        pair = [case]
        for label, posterior in (("primary", False), ("posterior", True)):
            record = row[label]
            assert_truth(record, truth)
            check_decision(record)
            max_error = max(max_error, assert_gains(panels, record["selected"], posterior)[0])
            if case in DOSE_CASES:
                max_error = max(max_error, replay_maxima(panels, record["selected"], posterior))
                reference = reference_panels(panels, True, 10, case)
                pair.append(replay_ranks(panels, reference, indices, record, posterior))
        if len(pair) > 1:
            ranks.append(pair)
    return {"ranks": ranks, "case_count": len(cases), "max_error": max_error}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("primary", "dose"))
    args = parser.parse_args()
    wall0, cpu0 = time.perf_counter(), time.process_time()
    runner = audit_calibration if args.stage == "primary" else audit_dose
    result = runner(physical_words(), chart_indices())
    result.update(wall_seconds=time.perf_counter() - wall0, cpu_seconds=time.process_time() - cpu0)
    (OUT / f"{args.stage}_plant_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)
