#!/usr/bin/env python3
"""Screen the six fixed W014 fields as first/last digram contractions."""

import hashlib
import itertools
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W014"))
from replay_rank_template import BODY_NAMES, INPUT, LITERALS, ORDERS, PLACEMENTS, load_eyes

import replay


SEED = 20261204320
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
OUT = ROOT / "results/work/W320/screen.json"


def contract(text):
    words = re.findall(r"[A-Z]+", unicodedata.normalize("NFC", text).upper())
    return tuple(token for word in words for token in (
        (word[:2], word[-2:]) if len(word) >= 4 else (word,)
    ))


HEADS, TAILS = zip(*(tuple(map(contract, pair)) for pair in LITERALS))


def extend(chart, equations):
    forward, inverse = map(dict.copy, chart)
    for token, glyph in equations:
        if forward.get(token, glyph) != glyph or inverse.get(glyph, token) != token:
            return None
        forward[token] = glyph
        inverse[glyph] = token
    return forward, inverse


def fields(bodies, forms, starts):
    return tuple(tuple(tuple(zip(form, body[left:left + len(form)]))
                       for body, left in zip(bodies, starts(form)))
                 for form in forms)


def head_charts(equations):
    slots = [tuple((i, chart) for i, cells in enumerate(rank)
                   if (chart := extend(({}, {}), cells)) is not None)
             for rank in equations]
    compatible = []
    for (a, chart_a), (b, chart_b) in itertools.product(*slots[:2]):
        if a == b:
            continue
        chart_ab = extend(chart_a, chart_b[0].items())
        if chart_ab is None:
            continue
        for c, chart_c in slots[2]:
            if c in (a, b):
                continue
            joined = extend(chart_ab, chart_c[0].items())
            if joined is not None:
                compatible.append(((a, b, c), joined))
    return tuple(map(len, slots)), compatible


def forecasts(heads, tails):
    training = set(itertools.chain.from_iterable(heads))
    return tuple(tuple((i, t) for i, t in enumerate(field) if t in training)
                 for field in tails)


def packing(witnesses, start=0, mask=0, chart=None):
    """Return one maximum packing, retaining the shared chart in the recursion."""
    room = (9 - bin(mask).count("1")) // 3
    if not room:
        return ()
    best = ()
    if chart is None:
        chart = {}, {}
    for i in range(start, len(witnesses)):
        bodies, candidate, candidate_mask = witnesses[i]
        if mask & candidate_mask:
            continue
        combined = extend(chart, candidate[0].items())
        if combined is None:
            continue
        found = (bodies,) + packing(witnesses, i + 1, mask | candidate_mask, combined)
        if len(found) > len(best):
            best = found
            if len(best) == room:
                break
    return best


def scan(bodies, heads=HEADS, tails=TAILS):
    opportunities = forecasts(heads, tails)
    quotas = all(len(opportunities[k]) >= 3 and
                 len({t for _, t in opportunities[k]}) >= 2 for k in (0, 2))
    result = []
    for left, gap in PLACEMENTS:
        opening = fields(bodies, heads, lambda _: (left,) * len(bodies))
        ending = fields(bodies, tails, lambda form: (len(b) - gap - len(form) for b in bodies))
        assert all(len(eq) == len(form)
                   for forms, grid in ((heads, opening), (tails, ending))
                   for form, cells in zip(forms, grid) for eq in cells)
        head_hits, trained = head_charts(opening)
        tail_hits = tuple(sum(extend(({}, {}), cells) is not None for cells in rank)
                          for rank in ending)
        orders = []
        for order in ORDERS:
            locked = 0
            witnesses = []
            if quotas:
                for bodies_in_rank_order, chart in trained:
                    claims = tuple(ending[formula][body]
                                   for body, formula in zip(bodies_in_rank_order, order))
                    if any(chart[0][token] != cells[i][1]
                           for formula, cells in zip(order, claims)
                           for i, token in opportunities[formula]):
                        continue
                    locked += 1
                    merged = extend(chart, itertools.chain.from_iterable(claims))
                    if merged is not None:
                        mask = sum(1 << body for body in bodies_in_rank_order)
                        witnesses.append((bodies_in_rank_order, merged, mask))
            selected = packing(witnesses)
            orders.append({
                "locked": locked,
                "witnesses": [bodies for bodies, _, _ in witnesses],
                "packing": selected,
            })
        result.append({"placement": (left, gap), "head_hits": head_hits, "tail_hits": tail_hits,
                       "trained": [ids for ids, _ in trained], "orders": orders})
    return result


def order_scores(rows):
    return tuple(max(len(placement["orders"][i]["packing"]) for placement in rows)
                 for i in range(len(ORDERS)))


def call(scores):
    peak = max(scores)
    return scores.index(peak) if peak >= 2 and scores.count(peak) == 1 else None


def make_plant(rng, mode, placement, order):
    forms = HEADS + TAILS
    head_types = sorted(set(itertools.chain.from_iterable(HEADS)))
    tail_types = sorted(set(itertools.chain.from_iterable(TAILS)))
    rank_types = [sorted(set(head + tail)) for head, tail in zip(HEADS, TAILS)]
    if mode == "split_fields":
        inventories = [head_types, tail_types]
    elif mode == "split_ranks":
        inventories = rank_types
    else:
        inventories = [sorted(set(itertools.chain.from_iterable(forms)))]
    available = [i for i in range(83) if i != 66]
    rng.shuffle(available)
    charts = []
    for inventory in inventories:
        charts.append(dict(zip(inventory, available[:len(inventory)])))
        del available[:len(inventory)]
    ranks = list(range(3)) * 3
    rng.shuffle(ranks)
    left, gap = placement
    bodies = []
    checked = 0
    for length, rank in zip(LENGTHS, ranks):
        body = [66]
        for _ in range(1, length):
            body.append(rng.choice([glyph for glyph in available if glyph != body[-1]]))
        formula = order[rank]
        head_chart = charts[rank] if mode == "split_ranks" else charts[0]
        tail_chart = charts[1] if mode == "split_fields" else head_chart
        head = HEADS[rank]
        tail = TAILS[formula]
        tail_left = length - gap - len(tail)
        body[left:left + len(head)] = list(map(head_chart.__getitem__, head))
        body[tail_left:tail_left + len(tail)] = list(map(tail_chart.__getitem__, tail))
        checked += replay.plant_fields(body, left, gap, head, tail, head_chart, tail_chart)
        assert all(a != b for a, b in zip(body, body[1:]))
        bodies.append(tuple(body))
    return tuple(bodies), ranks, checked


def shuffled(fields_, rng):
    output = []
    for field in fields_:
        cells = list(field)
        rng.shuffle(cells)
        assert Counter(cells) == Counter(field)
        output.append(tuple(cells))
    return tuple(output)


def grade(controls, eye_scores, eye, null_scores):
    true = eye_scores[0]
    ties = sum(max(scores) >= true for scores in null_scores)
    numerator = 1 + ties
    denominator = 1 + len(null_scores)
    calibrated = (
        sum(p["call"] == 0 for p in controls["shared"]) >= 18
        and all(p["call"] is None for group in ("split_fields", "split_ranks") for p in controls[group])
        and sum(p["call"] == 0 for p in controls["wrong_order"]) <= 2
    )
    if calibrated and all(not row["witnesses"] for placement in eye for row in placement["orders"]):
        verdict = "NOTHING"
    elif calibrated and call(eye_scores) == 0 and 20 * numerator <= denominator:
        verdict = "SIGNAL"
    else:
        verdict = "UNCLEAR"
    return verdict, numerator, denominator, calibrated


def main():
    begun = time.perf_counter()
    assert replay.source_tokens() == (HEADS, TAILS)
    rng = random.Random(SEED)
    controls = {}
    for mode, count in (("shared", 24), ("split_fields", 6), ("split_ranks", 6), ("wrong_order", 24)):
        receipts = []
        for i in range(count):
            placement = PLACEMENTS[i % len(PLACEMENTS)]
            order_id = 1 + i % (len(ORDERS) - 1) if mode == "wrong_order" else 0
            bodies, ranks, checked = make_plant(rng, mode, placement, ORDERS[order_id])
            rows = scan(bodies)
            replay.verify(bodies, HEADS, TAILS, rows)
            planted = rows[PLACEMENTS.index(placement)]
            scores = order_scores(rows)
            receipts.append({
                "placement": placement,
                "injected_order_id": order_id,
                "ranks": ranks,
                "scores": scores,
                "call": call(scores),
                "injected_order_triples": len(planted["orders"][order_id]["witnesses"]),
                "injected_chart_cells_replayed": checked,
            })
        controls[mode] = receipts
    after_controls = time.perf_counter()

    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    physical = replay.physical_eyes(raw)
    assert eyes == physical
    eye = scan(eyes)
    replay.verify(physical, HEADS, TAILS, eye)
    eye_scores = order_scores(eye)
    after_eye = time.perf_counter()

    rng = random.Random(SEED + 1)
    null = []
    null_max_triples = []
    null_max_trained = []
    for _ in range(399):
        heads, tails = shuffled(HEADS, rng), shuffled(TAILS, rng)
        rows = scan(eyes, heads, tails)
        replay.verify(physical, heads, tails, rows)
        null.append(order_scores(rows))
        null_max_triples.append(max(len(row["witnesses"]) for p in rows for row in p["orders"]))
        null_max_trained.append(max(len(p["trained"]) for p in rows))
    verdict, numerator, denominator, calibrated = grade(controls, eye_scores, eye, null)
    result = {
        "verdict": verdict,
        "body_names": BODY_NAMES,
        "body_lengths": list(map(len, eyes)),
        "csv_sha256": hashlib.sha256(raw).hexdigest(),
        "json_sha256": replay.json_sha256(),
        "heads": HEADS,
        "tails": TAILS,
        "opportunity": forecasts(HEADS, TAILS),
        "seed_synthetic": SEED,
        "seed_null": SEED + 1,
        "orders_zero_based": ORDERS,
        "control_calls_calibrated": calibrated,
        "controls": controls,
        "eye_by_placement": eye,
        "eye_scores": eye_scores,
        "null_scores": null,
        "null_max_triples": null_max_triples,
        "null_max_trained": null_max_trained,
        "p_numerator_denominator": [numerator, denominator],
        "seconds": {
            "controls_and_replay": after_controls - begun,
            "eye_and_replay": after_eye - after_controls,
            "null_and_replay": time.perf_counter() - after_eye,
        }
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("verdict", "eye_scores", "p_numerator_denominator",
                                                  "control_calls_calibrated", "seconds")}))


if __name__ == "__main__":
    main()
