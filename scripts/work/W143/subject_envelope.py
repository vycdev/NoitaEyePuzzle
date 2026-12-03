"""Certify a subject-only upper bound at every common opening start."""

import random
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from scripts.work.W143 import fork_sweep as sweep, plants, replay, root_split, screen


STARTS = range(3, 26)
SUBJECTS = tuple(dict.fromkeys(subject for subject, _ in screen.PAIRS))
MODES = ("pooled", "root_split")
CAP = 3
SEED = 202612031436
TINY_CASES = 160
OUTPUT = screen.RESULTS / "subject_envelope.json"


def witness(physical, panels, start, subject):
    seen = defaultdict(dict)
    aliases = defaultdict(dict)
    for panel in panels:
        for index, letter in enumerate(subject):
            position = start + index
            glyph = physical[panel][position]
            where = [screen.PANELS[panel], position]
            seen[glyph].setdefault(letter, where)
            aliases[letter].setdefault(glyph, where)
    conflicts = [(glyph, placements) for glyph, placements in seen.items() if len(placements) > 1]
    if conflicts:
        glyph, placements = conflicts[0]
        return {"glyph": glyph, "letter_sites": [[letter, *point] for letter, point in placements.items()]}
    letter, glyphs = next((letter, labels) for letter, labels in aliases.items() if len(labels) > CAP)
    return {"letter": letter, "glyph_sites": [[glyph, *point] for glyph, point in glyphs.items()]}


def check(bodies, physical, subject, start, mode):
    if mode == "root_split":
        upper = screen.training_evidence(bodies, subject, CAP, start, root_split.UPPER)
        _, reference = replay.training(physical, subject, CAP, start, root_split.UPPER)
        assert upper == reference
        initial = root_split.LOWER_TRAIN
        upper_ok = upper["chart"] is not None
    else:
        initial = screen.TRAIN
        upper_ok = True
    lower = screen.training_evidence(bodies, subject, CAP, start, initial)
    lower_cells, reference = replay.training(physical, subject, CAP, start, initial)
    assert lower == reference
    chart = lower["chart"]
    result = {"training_legal": upper_ok and chart is not None, "valid_panel_pairs": [], "rejections": []}
    if not result["training_legal"]:
        return result
    for pair in combinations(screen.TEST, 2):
        extra = [
            (bodies[panel][start + i], letter)
            for panel in pair for i, letter in enumerate(subject)
        ]
        accepts = screen.accepts(extra, CAP, chart)
        physical_cells = lower_cells + [
            cell for panel in pair for cell in replay.clauses(physical[panel], start, subject)
        ]
        assert accepts == replay.consistent(physical_cells, CAP)
        names = [screen.PANELS[panel] for panel in pair]
        if accepts:
            result["valid_panel_pairs"].append(names)
        else:
            result["rejections"].append({"panels": names, "witness": witness(physical, (*initial, *pair), start, subject)})
    return result


def tiny_controls():
    rng = random.Random(SEED)
    alphabet = "ABC"
    for _ in range(TINY_CASES):
        glyph_count = rng.randint(2, 5)
        glyphs = tuple(range(glyph_count))
        clauses = [(rng.choice(glyphs), rng.choice(alphabet)) for _ in range(rng.randrange(9))]
        cap = rng.randint(1, 3)
        used = sorted({glyph for glyph, _ in clauses})
        eligible = False
        for assignment in product(alphabet, repeat=len(used)):
            chart = dict(zip(used, assignment))
            if max(Counter(assignment).values(), default=0) <= cap and all(
                chart[glyph] == letter for glyph, letter in clauses
            ):
                eligible = True
                break
        assert screen.accepts(clauses, cap) == replay.consistent(clauses, cap) == eligible


def whole_controls():
    rng = random.Random(sweep.CONTROL_SEED)
    root_rng = random.Random(root_split.SEED)
    counts = Counter()
    for start in sweep.STARTS:
        end = start + sweep.SEPARATION
        for pair in screen.PAIRS:
            subject, _ = pair
            if start != screen.SUBJECT:
                chart = plants.chart_draw(rng)
                clean, text = plants.positive(pair, chart, rng, subject_start=start, confirmer_start=end)
                plants.unrelated(clean, text, chart, rng, confirmer_start=end)
                plants.switched(clean, chart, rng, confirmer_start=end)
                physical = plants.audited_bodies(clean, text, chart, confirmer_start=end)
                assert len(check(clean, physical, subject, start, "pooled")["valid_panel_pairs"]) == 10
                counts["pooled"] += 1
            chart = plants.chart_draw(root_rng)
            common, text = plants.positive(pair, chart, root_rng, subject_start=start, confirmer_start=end,
                                            training_panels=root_split.LOWER_TRAIN)
            clean, upper, _ = root_split.split_upper(common, chart, pair, start, root_rng)
            plants.unrelated(clean, text, chart, root_rng, confirmer_start=end)
            plants.switched(clean, chart, root_rng, confirmer_start=end)
            physical = plants.audited_bodies(clean, text, chart, confirmer_start=end, upper_chart=upper)
            assert len(check(clean, physical, subject, start, "root_split")["valid_panel_pairs"]) == 10
            counts["root_split"] += 1
    return dict(counts)


def main():
    clock = perf_counter()
    tiny_controls()
    controls = whole_controls()
    bodies = screen.eye_bodies()
    physical = replay.physical_eye()
    assert bodies == physical
    results = {}
    for mode in MODES:
        results[mode] = [
            {"subject_start": start, "subject": subject, **check(bodies, physical, subject, start, mode)}
            for start in STARTS
            for subject in SUBJECTS
        ]
    totals = {
        mode: {
            "legal_training_cells": sum(row["training_legal"] for row in results[mode]),
            "cells_admitting_two_heldout_subjects": sum(bool(row["valid_panel_pairs"]) for row in results[mode]),
            "compatible_panel_pairs": sum(len(row["valid_panel_pairs"]) for row in results[mode]),
        }
        for mode in MODES
    }
    report = {
        "cap": CAP, "controls": {"tiny_seed": SEED, "tiny_cases": TINY_CASES, "whole_cases": controls},
        "subject_starts": list(STARTS), "menu_totals": totals, "eye": results, "seconds": perf_counter() - clock,
    }
    screen.write_json(OUTPUT, report)
    print(totals)
    for mode in MODES:
        print(mode, [(row["subject_start"], row["subject"], row["valid_panel_pairs"])
                     for row in results[mode] if row["valid_panel_pairs"]])
    print(f"Subject envelope in {report['seconds']:.3f} s")


if __name__ == "__main__":
    main()
