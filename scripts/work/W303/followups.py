#!/usr/bin/env python3
"""W303 wider windows, a separate atlas component, and hard geometry controls."""

import argparse
import json
import random
from collections import Counter
from time import perf_counter

from screen import (
    GENERATED, HOLD, OUT, TRAIN, Screen, blocks, core_protected_certificate, digest, digits,
    label_of, null_draws, rank, read_csv, read_rows, save, shuffle, stamp,
)


def direction_renaming(panels, rng, targets=None, coordinates=(0, 1, 2)):
    """Apply one coordinate chart per physical panel, preserving Hamming distances."""
    if targets is None:
        targets = panels
    moved = panels.copy()
    for panel in sorted(targets):
        names = [list(range(5)) for _ in range(3)]
        for coordinate in coordinates:
            rng.shuffle(names[coordinate])
        translate = {
            label: label_of([names[c][symbol] for c, symbol in enumerate(digits(label))])
            for label in set(panels[panel])
        }
        moved[panel] = tuple(translate[label] for label in panels[panel])
    return moved


def make_menu(catalogue, panels):
    original_rows = {row: catalogue[row] for row in TRAIN + HOLD}
    component_train = tuple(f"P{i:02}" for i in range(1, 6))
    component_hold = tuple(f"P{i:02}" for i in range(6, 19))
    menu = []
    for width in (8, 12, 16, 24):
        menu.append((f"same_split_both_{width}", width, width,
                     Screen.build(original_rows, panels, width)))
        menu.append((f"same_split_holdout_{width}", 4, width,
                     Screen.build(original_rows, panels, 4, width)))
    for width in (4, 8, 12, 16, 24):
        menu.append((f"atlas_components_{width}", width, width,
                     Screen.build(catalogue, panels, width, train=component_train, hold=component_hold)))
    return menu


def geometry_signature(detailed):
    """Match eligibility and numbers/locations of different physical coordinates."""
    return {
        row: [
            None if predicted is None
            else tuple(i for i, (a, b) in enumerate(zip(digits(predicted), digits(observed))) if a != b)
            for _, _, _, _, _, predicted, observed, _ in batch
        ]
        for row, batch in detailed["comparisons"].items()
    }


def direction_zero(test, detailed):
    coordinates = {
        row: sorted({obs[-1][0] for obs in detailed["comparisons"][row] if obs[-1] is not None})
        for row in test.hold
    }
    possible_pairs = [(a, b, sorted(set(coordinates[a]) & set(coordinates[b])))
                      for a, b in test.pairs if set(coordinates[a]) & set(coordinates[b])]
    always_zero = not possible_pairs or not detailed["support"]["pass"]
    return {"one_pupil_coordinates_by_row": coordinates, "disjoint_pair_common_coordinates": possible_pairs,
            "exact_scores_if_certified": [0] if always_zero else None}


def scalar_record(observed, member_scores, menu_maxima, certified_zero=False):
    support = len(set(member_scores) | {observed}) > 1
    numerator = 1 + sum(null >= observed for null in menu_maxima)
    return {
        "histogram": Counter(member_scores), "sample_proves_mobility": support,
        "max_menu_rank_if_mobile": [numerator, len(menu_maxima) + 1] if support else None,
        "exact_scores_if_certified": [0] if certified_zero else None,
    }


def pack_scores(records, active):
    return [record[-1] if okay else 0 for record, okay in zip(records, active)]


def wider():
    start, tick = stamp(), perf_counter()
    panels, orientation = read_csv()
    atlas = read_rows(None)
    menu = make_menu(atlas, panels)
    observed = [test.score(panels, details=True) for _, _, _, test in menu]
    active = [record["support"]["pass"] for record in observed]
    actual = pack_scores([record["selected"] for record in observed], active)
    joint = {}
    groups = blocks(panels, orientation, atlas)
    for model, seed in (("occurrence", 3036001), ("direction", 3036002)):
        rng = random.Random(seed)
        draws = []
        for _ in range(999):
            alternate = (shuffle(panels, groups, rng) if model == "occurrence"
                         else direction_renaming(panels, rng))
            draws.append([test.score(alternate) for _, _, _, test in menu])
        vectors = [pack_scores(draw, active) for draw in draws]
        joint[model] = {
            "digest": digest(draws), "vectors": vectors, "maxima": [max(vector) for vector in vectors],
            "max_histogram": Counter(max(vector) for vector in vectors),
        }

    entries = []
    for i, (name, train_width, holdout_width, test) in enumerate(menu):
        detail = observed[i]
        declaration = core_protected_certificate(test, panels, groups, detail)
        direction = direction_zero(test, detail)
        entry = {
            "name": name, "training_width": train_width, "holdout_width": holdout_width,
            "train": test.train, "holdout": test.hold,
            "keep_counts": {row: len(comparisons) for row, comparisons in test.kept.items()},
            "geometry_digest": digest((test.kept, test.removed, test.pairs)),
            "observation_digest": digest(detail["comparisons"]),
            "train_rules": detail["train_rules"], "selected": detail["selected"],
            "positive_pairs": detail["positive_pairs"], "support": detail["support"],
            "max_menu_statistic": actual[i], "occurrence_certificate": declaration,
            "direction_certificate": direction,
        }
        for kind, cert in (("occurrence", declaration), ("direction", direction)):
            null = joint[kind]
            guaranteed = not active[i] or cert["exact_scores_if_certified"] == [0]
            series = [vector[i] for vector in null["vectors"]]
            if guaranteed:
                assert set(series) == {0} and actual[i] == 0
            entry[kind] = scalar_record(actual[i], series, null["maxima"], guaranteed)
        entries.append(entry)
    result = {
        "started_utc": start, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
        "joint": {kind: {k: v for k, v in data.items() if k != "vectors"} for kind, data in joint.items()},
        "settings": entries,
    }
    save(OUT / "wider.json", result)
    print(json.dumps({s["name"]: [s["support"]["holdout_total"], s["selected"][1:],
        s["occurrence"]["max_menu_rank_if_mobile"], s["direction"]["max_menu_rank_if_mobile"]]
        for s in entries}))
    print({"wall_seconds": result["wall_seconds"]})


def direction_draws(test, panels, seed):
    rng = random.Random(seed)
    return [test.score(direction_renaming(panels, rng)) for _ in range(399)]


def passes(observed, tail):
    return bool(
        observed["support"]["pass"] and observed["positive_pairs"]
        and tail["inclusive_tail_if_sample_mobile"] is not None
        and tail["inclusive_tail_if_sample_mobile"] <= .05
    )


def hard():
    start, tick = stamp(), perf_counter()
    fixtures = json.loads((GENERATED / "plant_packets.json").read_text())
    old = json.loads((OUT / "plants.json").read_text())
    cases, profiles = [], []
    for fixture, reported in zip(fixtures, old["pairs"]):
        case = fixture["case"]
        rows = fixture["rows"]
        positive = fixture["positive"]
        facing = fixture["orientation"]
        pairs = Screen.build(rows, positive).pairs
        test = Screen(rows, fixture["kept"], {}, pairs)
        targets = {legs[1][0] for legs in rows.values()}
        posed = direction_renaming(positive, random.Random(3037100 + case),
                                  targets, (fixture["true_rule"][0],))
        assert test.support(posed) == test.support(positive)
        assert digest(test.support(positive)) == digest(reported["support"])
        positive_score, harder_score = [test.score(packet, details=True) for packet in (positive, posed)]
        assert geometry_signature(positive_score) == geometry_signature(harder_score)
        modes = {}
        for name, packet, observed, seed in (
            ("positive", positive, positive_score, 3037300 + case),
            ("hard", posed, harder_score, 3037400 + case),
        ):
            direction = rank(observed["selected"], direction_draws(test, packet, seed))
            if name == "positive":
                occurrence = reported["positive"]["null"]
            else:
                strata = blocks(packet, facing, rows)
                occurrence = rank(observed["selected"], null_draws(test, packet, strata, 3037200 + case))
            modes[name] = {
                "selected": observed["selected"], "positive_pairs": observed["positive_pairs"],
                "occurrence": occurrence, "direction": direction,
                "occurrence_flag": passes(observed, occurrence),
                "both_flag": passes(observed, occurrence) and passes(observed, direction),
            }
        profiles.append({"case": case, "hard": posed})
        cases.append({"case": case, "planted_rule": fixture["true_rule"], **modes})
    save(GENERATED / "hard_packets.json", profiles)
    counts = {
        name: {kind: sum(item[name][f"{kind}_flag"] for item in cases)
               for kind in ("occurrence", "both")} for name in ("positive", "hard")
    }
    output = {"started_utc": start, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
              "counts": counts, "cases": cases}
    save(OUT / "hard.json", output)
    print({"counts": counts, "wall_seconds": output["wall_seconds"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("wider", "hard"))
    args = parser.parse_args()
    {"wider": wider, "hard": hard}[args.study]()
