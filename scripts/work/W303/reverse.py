#!/usr/bin/env python3
"""Joint max test over chart direction, flank widths, and the two pupil frames."""

import json
import random
from collections import Counter
from itertools import product
from time import perf_counter

from followups import direction_renaming
from geometry_bound import SPLITS
from screen import (
    OUT, Screen, blocks, charts, digest, edit_rule, local_flanks, read_csv, read_rows,
    save, shuffle, stamp,
)

HALF_TURN = (0, 3, 4, 1, 2)
COUNT_BITS = getattr(int, "bit_count", lambda number: bin(number).count("1"))
FRAMES = ("physical", "half_turn")


def scope_menu(rows, panels, orientations):
    """Compile exact eligible site masks; all declared nulls preserve these masks."""
    lengths = {panel: len(body) for panel, body in panels.items()}
    sites, index = [], {}
    for reverse in (False, True):
        directional = {row: legs[::-1] if reverse else legs for row, legs in rows.items()}
        fixed = charts(panels, directional)
        for row, legs in directional.items():
            for side, offset, left, right in local_flanks(legs, lengths, 24):
                predicted = fixed[row].get(panels[left[0]][left[1]])
                if predicted is None:
                    continue
                key = (row, left, right)
                index[key] = 1 << len(sites)
                sites.append((row, side, offset, left, right, predicted, orientations[right[0]][right[1]]))

    def scope_row_mask(row, locations):
        return sum(index.get((row, left, right), 0) for _, _, left, right in locations)

    signatures, geometry_rows = {}, []
    for split, training, holdout in SPLITS:
        for train_reverse, hold_reverse in product((False, True), repeat=2):
            subset = {}
            for row in training + holdout:
                reverse = train_reverse if row in training else hold_reverse
                subset[row] = rows[row][::-1] if reverse else rows[row]
            for t, h in product(range(1, 25), repeat=2):
                test = Screen.build(subset, panels, t, h, training, holdout)
                by_row = {row: scope_row_mask(row, refs) for row, refs in test.kept.items()}
                train_mask = sum(by_row[row] for row in training)
                hold_mask = sum(by_row[row] for row in holdout)
                pairs_mask = tuple((by_row[a], by_row[b]) for a, b in test.pairs if by_row[a] and by_row[b])
                support = COUNT_BITS(hold_mask) >= 8 and bool(pairs_mask)
                key = (split, train_reverse, hold_reverse, t, h)
                geometry_rows.append((*key, support))
                if support:
                    signatures.setdefault((train_mask, hold_mask, pairs_mask), []).append(key)
    return sites, signatures, geometry_rows


def current_rule_masks(sites, original, alternate, rename_core):
    translate = {}
    if rename_core:
        translate = {
            panel: dict(zip(original[panel], alternate[panel])) for panel in alternate
        }
    modes = {frame: {} for frame in FRAMES}
    for i, (_, _, _, _, (target, j), expected, facing) in enumerate(sites):
        name = translate[target][expected] if rename_core else expected
        rule = edit_rule(name, alternate[target][j])
        if rule is None:
            continue
        physical, head, tail = rule
        turned = (physical, HALF_TURN[head], HALF_TURN[tail]) if facing == 1 else rule
        bit = 1 << i
        for frame, key in zip(FRAMES, (rule, turned)):
            masks = modes[frame]
            masks[key] = masks.get(key, 0) | bit
    return modes


def score_frame(scopes, rule_masks, with_details=False):
    selected, maxima = {}, 0
    details = []
    for (training, holdout, pairs), keys in scopes.items():
        if training not in selected:
            counts = ((COUNT_BITS(mask & training), rule) for rule, mask in rule_masks.items())
            ranked = min(counts, key=lambda x: (-x[0], x[1]), default=(0, None))
            selected[training] = ranked
        train_hits, rule = selected[training]
        if train_hits == 0:
            continue
        rule_mask = rule_masks[rule]
        hold_hits = rule_mask & holdout
        if not any((hold_hits & a) and (hold_hits & b) for a, b in pairs):
            continue
        strength = COUNT_BITS(hold_hits)
        maxima = max(strength, maxima)
        if with_details:
            details.append((keys, rule, train_hits, strength, hold_hits))
    return maxima, details


def score_both(sites, scopes, original, alternate, rename_core, detail=False):
    alternatives = current_rule_masks(sites, original, alternate, rename_core)
    return {frame: score_frame(scopes, alternatives[frame], detail) for frame in FRAMES}


def occurrence_witnesses(bits, sites, frame, panels):
    data = []
    while bits:
        bit = bits & -bits
        row, side, offset, source, target, expected, facing = sites[bit.bit_length() - 1]
        observed = panels[target[0]][target[1]]
        data.append({"row": row, "side": side, "offset": offset, "source": source, "target": target,
                     "predicted": expected, "observed": observed, "triangle": ("up", "down")[facing],
                     "native_rule": edit_rule(expected, observed), "frame": frame})
        bits ^= bit
    return data


def run():
    start, tick = stamp(), perf_counter()
    panels, orientation = read_csv()
    atlas = read_rows(None)
    sites, scopes, original = scope_menu(atlas, panels, orientation)
    actual = score_both(sites, scopes, panels, panels, False, detail=True)
    observed = max(score for score, _ in actual.values())
    observed_receipt = {}
    for frame, (score_value, details) in actual.items():
        nonzero = [
            {"scope_ids": keys, "rule": rule, "training_hits": training_count, "score": strength,
             "witnesses": occurrence_witnesses(hit_mask, sites, frame, panels)}
            for keys, rule, training_count, strength, hit_mask in details
        ]
        histogram = Counter()
        for metadata in nonzero:
            histogram[metadata["score"]] += len(metadata["scope_ids"])
        histogram[0] = len(original) - sum(histogram.values())
        observed_receipt[frame] = {"maximum": score_value, "histogram": histogram, "nonzero": nonzero}

    strata = blocks(panels, orientation, atlas)
    controls = {}
    for kind, seed in (("occurrence", 3038001), ("direction", 3038002)):
        rng = random.Random(seed)
        moves = []
        for _ in range(999):
            alternate = (shuffle(panels, strata, rng) if kind == "occurrence"
                         else direction_renaming(panels, rng))
            paired = score_both(sites, scopes, panels, alternate, kind == "direction")
            moves.append(tuple(paired[frame][0] for frame in FRAMES))
        maximums = [max(scored) for scored in moves]
        mobility = len(set(maximums) | {observed}) > 1
        controls[kind] = {
            "digest": digest(moves), "max_histogram": Counter(maximums),
            "frame_histograms": {frame: Counter(x[i] for x in moves) for i, frame in enumerate(FRAMES)},
            "sample_proves_mobility": mobility,
            "inclusive_rank_if_mobile": [1 + sum(null >= observed for null in maximums), 1000] if mobility else None,
        }
    result = {
        "started_utc": start, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
        "menu_size": 2 * len(original),
        "eligible_scopes_per_frame": sum(item[-1] for item in original),
        "distinct_active_signatures_per_frame": len(scopes), "eligible_flank_references": len(sites),
        "support_digest": digest(original), "observed_maximum": observed,
        "frames": observed_receipt, "nulls": controls,
    }
    save(OUT / "reverse.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "frames"}))
    print({k: v["histogram"] for k, v in observed_receipt.items()})


if __name__ == "__main__":
    run()
