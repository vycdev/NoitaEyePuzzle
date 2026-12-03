"""Calibrate the rotated-bank screen under fixed order and changing weights."""

import argparse
import bisect
import json
import time

import numpy as np

from audit import EDGES, OUT, assert_gains, count_tables, literal_mapping, physical_words
from plant_audit import chart_indices, check_decision, draw_replay, reference_panels, replay_maxima, replay_ranks
from screen import BANKS, GLYPH_BANK, decision, emission_words, rank_map
from screen import counts_of, read_eye, rng_for, select, shuffled_counts, write_receipt


FLAT_SCHEDULE = (1., 1., 1.)
UNEQUAL = (.5, 1., 1.5)
CROSSED = (1.5, 1., .5)
CELLS = (
    ("stationary", FLAT_SCHEDULE, FLAT_SCHEDULE, True),
    ("weaker_holdout", FLAT_SCHEDULE, (.5, .5, .5), True),
    ("stronger_holdout", FLAT_SCHEDULE, (1.5, 1.5, 1.5), True),
    ("unequal_banks", UNEQUAL, UNEQUAL, True),
    ("crossed_banks", UNEQUAL, CROSSED, True),
    ("scrambled_stationary", FLAT_SCHEDULE, FLAT_SCHEDULE, False),
    ("scrambled_crossed", UNEQUAL, CROSSED, False),
)


def shaped_packet(predecessors, tapes, training, holdout, shared, case, stage=None):
    rng = rng_for((14 if shared else 16) if stage is None else stage, case)
    ranks = rng.permutation(np.arange(1, 29))
    truth = None
    if shared:
        truth = rng.integers(28, size=3)
        glyph_ranks = ranks[rank_map(truth[None, :])[0]]
    else:
        omit = rng.integers(28)
        glyph_ranks = np.concatenate((ranks, rng.permutation(ranks),
                                      rng.permutation(np.delete(ranks, omit))))
    words = []
    for i, (predecessor, tape) in enumerate(zip(predecessors, tapes, strict=True)):
        schedule = training if i < 6 else holdout
        laws = np.zeros((3, 83))
        for b, (bank, exponent) in enumerate(zip(BANKS, schedule, strict=True)):
            weights = glyph_ranks[bank].astype(float) ** -exponent
            laws[b, bank] = weights / weights.sum()
        word = emission_words(laws[tape], predecessor, 1, rng)[0]
        assert word[0] != predecessor and np.all(word[1:] != word[:-1])
        assert np.array_equal(GLYPH_BANK[word], tape)
        words.append(word)
    return counts_of(words), truth


def run_stress(cpu_cap):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    predecessors, words = read_eye()
    tapes = tuple(GLYPH_BANK[word] for word in words)
    rows = []
    for name, training, holdout, shared in CELLS:
        cases = []
        for case in range(48):
            if time.process_time() - cpu0 > cpu_cap:
                break
            panels, _ = shaped_packet(predecessors, tapes, training, holdout, shared, case)
            observation = select(panels[None, :, :], capture_ties=True)[0]
            controls = shuffled_counts(panels, rng_for(15, case), global_charts=True)
            cases.append({"case": case, "selected": observation,
                          "decision": decision(observation, select(controls))})
        if not cases:
            break
        rows.append({"name": name, "training": training, "holdout": holdout,
                     "shared": shared, "cases": cases})
        print(f"{name}: {len(cases)} cases, {time.process_time() - cpu0:.1f} CPU seconds", flush=True)
        if len(cases) != 48:
            break
    write_receipt("order_stress.json", {
        "cells": rows, "capped": sum(len(row["cases"]) for row in rows) != 48 * len(CELLS),
        "cpu_seconds": time.process_time() - cpu0, "wall_seconds": time.perf_counter() - wall0,
    })


def independent_packet(words, training, holdout, shared, case, stage=None):
    if stage is None:
        stage = 14 if shared else 16
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([19520261203, stage, case])))
    source = rng.permutation(np.arange(1, 29)).tolist()
    truth = None
    if shared:
        truth = rng.integers(28, size=3).tolist()
        chart = literal_mapping(truth)
        ranks = [source[r] for r in chart]
    else:
        absent = int(rng.integers(28))
        ranks = source + rng.permutation(source).tolist()
        ranks += rng.permutation([r for i, r in enumerate(source) if i != absent]).tolist()
    regenerated = []
    for p, physical in enumerate(words):
        fixed_banks = [bisect.bisect_right(EDGES, glyph) - 1 for glyph in physical[25:]]
        weights = np.zeros((3, 83))
        for b, (a, z) in enumerate(zip(EDGES[:-1], EDGES[1:], strict=True)):
            exponent = (training if p < 6 else holdout)[b]
            profile = np.array(ranks[a:z], dtype=float) ** -exponent
            weights[b, a:z] = profile / profile.sum()
        regenerated.append(draw_replay(fixed_banks, physical[24], weights, rng))
    return count_tables(regenerated), truth


def audit_stress():
    wall0, cpu0 = time.perf_counter(), time.process_time()
    words = physical_words()
    cells = json.loads((OUT / "order_stress.json").read_text())["cells"]
    indices = chart_indices()
    audited = {}
    error = 0.
    case_count = 0
    for cell in cells:
        for row in cell["cases"]:
            case = row["case"]
            panels, _ = independent_packet(words, cell["training"], cell["holdout"], cell["shared"], case)
            check_decision(row)
            error = max(error, assert_gains(panels, row["selected"])[0])
            case_count += 1
            if case == 0:
                error = max(error, replay_maxima(panels, row["selected"], False))
                refs = reference_panels(panels, True, 15, case)
                audited[cell["name"]] = replay_ranks(panels, refs, indices, row, False)
    write_receipt("stress_audit.json", {
        "upper_hits": audited, "cases": case_count, "max_error": error,
        "cpu_seconds": time.process_time() - cpu0, "wall_seconds": time.perf_counter() - wall0,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "audit"))
    parser.add_argument("--cpu-cap", type=float, default=405)
    args = parser.parse_args()
    if args.stage == "audit":
        audit_stress()
    else:
        run_stress(args.cpu_cap)
