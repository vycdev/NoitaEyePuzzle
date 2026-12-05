#!/usr/bin/env python3
"""Screen the free-location contraction with a single-word alternate spelling."""

import itertools
import json
import random
import re
import time
import unicodedata
from collections import Counter

from free import free_scan, location_counts, make_free_plant
from free_replay import verify_free
from replay import physical_eyes, relation_ok
from screen import HEADS, INPUT, LITERALS, ORDERS, ROOT, SEED, TAILS, call, forecasts, load_eyes


OUT = ROOT / "results/work/W320/shorter.json"
WORDS = tuple(tuple(re.findall(r"[A-Z]+", unicodedata.normalize("NFC", pair[j]).upper()))
              for j in range(2) for pair in LITERALS)
LONG = sorted({word for field in WORDS for word in field if len(word) >= 4})
RULES = (("", "both"),) + tuple(itertools.product(LONG, ("first", "last")))


def fields(word_fields, rule):
    word_type, choice = rule
    result = []
    for words in word_fields:
        tokens = []
        for word in words:
            if len(word) < 4:
                tokens.append(word)
            else:
                if word != word_type or choice != "last":
                    tokens.append(word[:2])
                if word != word_type or choice != "first":
                    tokens.append(word[-2:])
        result.append(tuple(tokens))
    return tuple(result)


def independently_shorten(word_fields, rule, original):
    """Mask a position out of the expanded fields, including across recurrences."""
    for words, expanded in zip(word_fields, original):
        i = 0
        keep = []
        for word in words:
            width = 1 + (len(word) >= 4)
            for j in range(width):
                omit = word == rule[0] and (
                    (j == 0 and rule[1] == "last") or (j == 1 and rule[1] == "first")
                )
                if not omit:
                    keep.append(expanded[i + j])
            i += width
        assert i == len(expanded)
        yield tuple(keep)


def signature(forms):
    names = {}
    return tuple(tuple(names.setdefault(t, len(names)) for t in field) for field in forms)


def equivalent(first, second):
    return (tuple(map(len, first)) == tuple(map(len, second))
            and relation_ok(set(zip(itertools.chain.from_iterable(first),
                                    itertools.chain.from_iterable(second)))))


def opportunity(forms):
    counts = tuple((len({t for _, t in rows}), len(rows)) for rows in forecasts(forms[:3], forms[3:]))
    return counts, all(counts[k][0] >= 2 and counts[k][1] >= 3 for k in (0, 2))


def uniform(word_fields, side):
    return tuple(tuple(word if len(word) < 4 else word[:2] if side == "first" else word[-2:]
                       for word in words) for words in word_fields)


def census_forms(word_fields):
    variants = []
    original = fields(word_fields, RULES[0])
    representative = {}
    for rule in RULES:
        forms = fields(word_fields, rule)
        if forms != tuple(independently_shorten(word_fields, rule, original)):
            raise AssertionError(f"source omission discrepancy for {rule}")
        shape = signature(forms)
        seen = representative.get(shape)
        if seen is None:
            representative[shape] = forms, [rule]
        else:
            assert equivalent(forms, seen[0])
            seen[1].append(rule)
        variants.append((rule, forms))
    # Verify both directions of the equivalence classification with a literal relation check.
    for (a, _), (b, _) in itertools.combinations(representative.values(), 2):
        assert not equivalent(a, b)
    return variants, tuple(representative.values())


def joint_scan(bodies, shapes, keep=False):
    peak = [0] * len(ORDERS)
    main_cache = {}, {}
    replay_cache = {}, {}
    evidence = []
    best_heads = 0
    best_pairs = 0
    any_layout = False
    for forms, aliases in shapes:
        heads, tails = forms[:3], forms[3:]
        record = free_scan(bodies, heads, tails, main_cache)
        verify_free(bodies, heads, tails, record, replay_cache)
        counts, eligible = opportunity(forms)
        assert eligible or not any(record["layouts"])
        peak = [max(a, b) for a, b in zip(peak, record["scores"])]
        any_layout |= any(record["layouts"])
        best_heads = max(best_heads, len(record["trained"]))
        best_pairs = max(best_pairs, record["head_pairs"])
        if keep:
            evidence.append({
                "rules": aliases, "forms": forms, "forecast_types_and_cells": counts,
                "eligible": eligible, "layout_count_by_order": location_counts(tuple(map(len, bodies)), heads, tails),
                "scan": record,
            })
    return tuple(peak), best_heads, best_pairs, any_layout, evidence


def permute_words(rng):
    out = []
    for field in WORDS:
        copy = list(field)
        rng.shuffle(copy)
        assert Counter(copy) == Counter(field)
        out.append(tuple(copy))
    return tuple(out)


def main():
    begun = time.process_time()
    assert len(LONG) == 19 and fields(WORDS, RULES[0]) == HEADS + TAILS
    variants, shapes = census_forms(WORDS)
    omissions = [(rule, form) for rule, form in variants[1:] if opportunity(form)[1]
                 and all(a != b for field in form for a, b in zip(field, field[1:]))]
    rng = random.Random(SEED + 4)
    controls = {}
    for mode, count in (("shared", 24), ("split_shared_labels", 12), ("wrong_order", 24)):
        arm = []
        for i in range(count):
            crossed = mode == "wrong_order"
            order_id = 1 + i % (len(ORDERS) - 1) if crossed else 0
            offset = len(omissions) // 2 if crossed else 0
            rule, forms = omissions[(i + offset) % len(omissions)]
            bodies, locations, cells = make_free_plant(rng, mode, i + 2, ORDERS[order_id],
                                                       forms[:3], forms[3:], min_gap=1)
            scores, max_heads, max_pairs, _, _ = joint_scan(bodies, shapes)
            injected = free_scan(bodies, forms[:3], forms[3:])
            by_rank = [[b for b, (rank, _, _) in enumerate(locations) if rank == r] for r in range(3)]
            true_layouts = {(ids, tuple(locations[b][1] for b in ids),
                             tuple(locations[b][2] for b in ids)) for ids in itertools.product(*by_rank)}
            arm.append({
                "rule": rule, "injected_order_id": order_id, "locations": locations,
                "scores": scores, "call": call(scores), "head_triples": max_heads,
                "head_pairs": max_pairs, "injected_chart_cells_replayed": cells,
                "injected_layouts": len(true_layouts.intersection(injected["layouts"][order_id])),
            })
        controls[mode] = arm
    after_control = time.process_time()

    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    eye_scores, eye_heads, eye_pairs, any_layout, evidence = joint_scan(eyes, shapes, keep=True)
    after_eye = time.process_time()
    rng = random.Random(SEED + 5)
    null = []
    for _ in range(399):
        _, shuffled = census_forms(permute_words(rng))
        scores, head_triples, head_pairs, any_null_layout, _ = joint_scan(eyes, shuffled)
        null.append([max(scores), head_triples, head_pairs, len(shuffled), any_null_layout])

    calibrated = (
        sum(p["call"] == 0 for p in controls["shared"]) >= 18
        and all(p["call"] is None for p in controls["split_shared_labels"])
        and sum(p["call"] == 0 for p in controls["wrong_order"]) <= 2
    )
    numerator = 1 + sum(row[0] >= eye_scores[0] for row in null)
    result = {
        "variants": RULES,
        "shapes": len(shapes),
        "eligible_shapes": sum(opportunity(forms)[1] for forms, _ in shapes),
        "plant_eligible_omissions": len(omissions),
        "uniform": {side: opportunity(uniform(WORDS, side)) for side in ("first", "last")},
        "synthetic_seed": SEED + 4,
        "null_seed": SEED + 5,
        "eye_by_shape": evidence,
        "eye_scores": eye_scores,
        "max_eye_head_triples": eye_heads,
        "max_eye_head_pairs": eye_pairs,
        "any_eye_layout": any_layout,
        "p_numerator_denominator": [numerator, 1 + len(null)],
        "calibrated": calibrated,
        "controls": controls,
        "null_columns": ["max_packing", "max_head_triples", "max_head_pairs", "shape_count", "any_layout"],
        "null": null,
        "cpu_seconds": {
            "controls_and_replay": after_control - begun,
            "eye_and_replay": after_eye - after_control,
            "null_and_replay": time.process_time() - after_eye,
        },
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    keys = ("shapes", "eligible_shapes", "plant_eligible_omissions", "eye_scores", "max_eye_head_triples",
            "max_eye_head_pairs", "any_eye_layout", "calibrated", "p_numerator_denominator", "cpu_seconds")
    print(json.dumps({key: result[key] for key in keys}))


if __name__ == "__main__":
    main()
