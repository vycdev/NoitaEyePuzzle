"""Test the fixed name pairs with a single stationary chart per root branch."""

import argparse
import random
from collections import Counter
from time import perf_counter

from scripts.work.W143 import fork_sweep as sweep, plants, replay, screen


UPPER, LOWER_TRAIN = (0, 1, 2), (3,)
SEED = 202612031434
PERMUTATION_CAP = 64
CONTROLS = screen.RESULTS / "root_controls.json"
SEALED = screen.RESULTS / "root_predictions.json"
REPORT = screen.RESULTS / "root_split.json"


def prepare(bodies):
    return {
        str(start): {
            str(cap): [
                {
                    "upper": screen.training_evidence(bodies, subject, cap, start, UPPER),
                    "lower": screen.prepare(bodies, subject, len(word), cap, start,
                                            start + sweep.SEPARATION, LOWER_TRAIN),
                }
                for subject, word in screen.PAIRS
            ]
            for cap in screen.CAPS
        }
        for start in sweep.STARTS
    }


def grade(bodies, pairs, prepared):
    counts = {str(cap): Counter() for cap in screen.CAPS}
    menu = {}
    for start in sweep.STARTS:
        key = str(start)
        menu[key] = {}
        for cap in screen.CAPS:
            limit = str(cap)
            rows = []
            for (subject, word), case in zip(pairs, prepared[key][limit]):
                row = screen.grade(bodies, subject, word, cap, case["lower"], start, start + sweep.SEPARATION)
                rows.append(row)
                if case["upper"]["chart"] is not None:
                    counts[limit]["maximum"] = max(counts[limit]["maximum"], row["score"])
                    counts[limit]["joint_heldout"] += sum(
                        panel["joint_with_training"] for panel in row["panels"].values())
            menu[key][limit] = rows
    return menu, {cap: {"maximum": row["maximum"], "joint_heldout": row["joint_heldout"]}
                  for cap, row in counts.items()}


def verifier(bodies, prepared):
    states = {}
    for start in sweep.STARTS:
        for cap in screen.CAPS:
            for index, (subject, word) in enumerate(screen.PAIRS):
                _, upper = replay.training(bodies, subject, cap, start, UPPER)
                lower = replay.examine(bodies, subject, len(word), cap, start,
                                       start + sweep.SEPARATION, LOWER_TRAIN)
                assert prepared[str(start)][str(cap)][index] == {"upper": upper, "lower": lower[1]}
                states[start, cap, index] = upper["chart"] is not None, lower

    def verify(pairs, menu, totals):
        for cap in screen.CAPS:
            scores = [0]
            joints = 0
            for start in sweep.STARTS:
                for index, (subject, word) in enumerate(pairs):
                    legal, lower = states[start, cap, index]
                    expected = replay.grade(bodies, subject, word, cap, lower, start, start + sweep.SEPARATION)
                    assert menu[str(start)][str(cap)][index] == expected
                    if legal:
                        scores.append(expected["score"])
                        joints += sum(panel["joint_with_training"] for panel in expected["panels"].values())
            assert totals[str(cap)] == {"maximum": max(scores), "joint_heldout": joints}

    return verify


def split_upper(bodies, chart, pair, start, rng):
    shared = set(bodies[0][:2])
    may_move = [glyph for glyph in plants.GLYPHS if glyph not in shared]
    for attempt in range(1, PERMUTATION_CAP + 1):
        change = dict(zip(may_move, rng.sample(may_move, len(may_move))))
        change.update({glyph: glyph for glyph in shared})
        if change[bodies[0][2]] == bodies[3][2]:
            continue
        switched = tuple(tuple(change[glyph] for glyph in body) if panel in UPPER else body
                         for panel, body in enumerate(bodies))
        merged = screen.training_evidence(switched, pair[0], 3, start)
        if merged["chart"] is None:
            upper_chart = {letter: tuple(change[glyph] for glyph in values) for letter, values in chart.items()}
            assert screen.training_evidence(switched, pair[0], 3, start, UPPER)["chart"] is not None
            assert screen.training_evidence(switched, pair[0], 3, start, LOWER_TRAIN)["chart"] is not None
            return switched, upper_chart, attempt
    raise AssertionError("Split-chart positive permutation budget exhausted.")


def controls():
    clock = perf_counter()
    rng = random.Random(SEED)
    receipts = []
    for start in sweep.STARTS:
        end = start + sweep.SEPARATION
        for index, pair in enumerate(screen.PAIRS):
            chart = plants.chart_draw(rng)
            common, text = plants.positive(pair, chart, rng, subject_start=start, confirmer_start=end,
                                           training_panels=LOWER_TRAIN)
            clean, upper_chart, attempts = split_upper(common, chart, pair, start, rng)
            unrelated, other_text = plants.unrelated(clean, text, chart, rng, confirmer_start=end)
            switched, changed_chart = plants.switched(clean, chart, rng, confirmer_start=end)
            arms = (
                ("positive", clean, text, None),
                ("unrelated", unrelated, other_text, None),
                ("suffix_switch", switched, text, changed_chart),
            )
            result = {"subject_start": start, "confirmer_start": end, "pair": index + 1,
                      "permutations_tried": attempts}
            for name, bodies, actual, alternate in arms:
                physical = plants.audited_bodies(bodies, actual, chart, alternate, confirmer_start=end,
                                                  upper_chart=upper_chart)
                prepared = prepare(bodies)
                menu, totals = grade(bodies, screen.PAIRS, prepared)
                verifier(physical, prepared)(screen.PAIRS, menu, totals)
                result[name] = {
                    "nominated_lower_score": menu[str(start)]["3"][index]["score"],
                    "maximum": totals["3"]["maximum"],
                }
            receipts.append(result)
    passed = all(row["positive"]["nominated_lower_score"] >= 2
                 and row["unrelated"]["maximum"] < 2 and row["suffix_switch"]["maximum"] < 2
                 for row in receipts)
    screen.write_json(CONTROLS, {
        "seed": SEED, "passed": passed, "cases": receipts,
        "audited_body_cells": len(receipts) * 3 * sum(screen.LENGTHS), "seconds": perf_counter() - clock,
    })
    print(f"Root-split controls passed: {passed}")
    assert passed


def seal_eye():
    assert screen.read_json(CONTROLS)["passed"]
    print("Sealed", screen.write_json(SEALED, prepare(screen.eye_bodies())))


def grade_eye():
    clock = perf_counter()
    assert screen.read_json(CONTROLS)["passed"]
    bodies = screen.eye_bodies()
    physical = replay.physical_eye()
    assert physical == bodies
    prepared = screen.read_json(SEALED)
    verify = verifier(physical, prepared)
    observed_menu, totals = grade(bodies, screen.PAIRS, prepared)
    verify(screen.PAIRS, observed_menu, totals)
    observed = {cap: value["maximum"] for cap, value in totals.items()}
    permutation_scores = {key: Counter() for key in observed}
    for pairs in screen.null_pairs():
        menu, counts = grade(bodies, pairs, prepared)
        verify(pairs, menu, counts)
        for key in counts:
            permutation_scores[key][counts[key]["maximum"]] += 1
    permutation_tails = sweep.tails(permutation_scores, observed, screen.DRAWS)

    suffix_rng = random.Random(sweep.SUFFIX_SEED)
    forks = screen.verify_openings(physical)
    histograms = [Counter(body) for body in physical]
    shuffled_scores = {key: Counter() for key in observed}
    valid_draws = 0
    for _ in range(sweep.SUFFIX_DRAWS):
        matched, _ = sweep.suffix_null(bodies, histograms, forks, suffix_rng)
        if matched is None:
            break
        null_prepared = prepare(matched)
        menu, counts = grade(matched, screen.PAIRS, null_prepared)
        verifier(matched, null_prepared)(screen.PAIRS, menu, counts)
        for key in counts:
            shuffled_scores[key][counts[key]["maximum"]] += 1
        valid_draws += 1
    shuffled_tails = sweep.tails(shuffled_scores, observed, sweep.SUFFIX_DRAWS)

    if valid_draws != sweep.SUFFIX_DRAWS:
        verdict = "UNCLEAR"
    elif observed["3"] >= 2 and max(permutation_tails["3"]["p"], shuffled_tails["3"]["p"]) <= 0.05:
        verdict = "SIGNAL"
    elif totals["3"]["joint_heldout"]:
        verdict = "UNCLEAR"
    else:
        verdict = "NOTHING"
    report = {
        "verdict": verdict, "predictions_sha256": screen.file_hash(SEALED),
        "subject_starts": sweep.STARTS, "separation": sweep.SEPARATION,
        "upper_branch_training": [screen.PANELS[panel] for panel in UPPER],
        "lower_branch_training": [screen.PANELS[panel] for panel in LOWER_TRAIN],
        "observed_counts": totals,
        "observed_menu": observed_menu,
        "permutation_null": {"draws": screen.DRAWS, "seed": screen.SEED, "tails": permutation_tails},
        "suffix_null": {"completed_draws": valid_draws, "draw_cap": sweep.SUFFIX_DRAWS,
                        "seed": sweep.SUFFIX_SEED, "tails": shuffled_tails},
        "seconds": perf_counter() - clock,
    }
    screen.write_json(REPORT, report)
    print(f"Root-split {verdict}: score {observed['3']}, {totals['3']['joint_heldout']} legal held-out cases, "
          f"{valid_draws} suffix draws, {report['seconds']:.3f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "seal-eye", "grade-eye"))
    stage = parser.parse_args().stage
    {"controls": controls, "seal-eye": seal_eye, "grade-eye": grade_eye}[stage]()


if __name__ == "__main__":
    main()
