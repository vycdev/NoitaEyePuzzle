#!/usr/bin/env python3
"""Exhaust all nonoverlapping positions of the same six contracted fields."""

import itertools
import json
import math
import random
import time
from collections import defaultdict
from dataclasses import dataclass

from screen import (BODY_NAMES, HEADS, INPUT, LENGTHS, ORDERS, ROOT, SEED, TAILS,
                    call, extend, forecasts, load_eyes, packing)
from replay import physical_eyes, plant_fields
from free_replay import verify_free


OUT = ROOT / "results/work/W320/free.json"


@dataclass(frozen=True)
class Window:
    body: int
    left: int
    values: tuple
    chart: tuple


def local_windows(bodies, form):
    windows = []
    for body, values in enumerate(bodies):
        for left in range(len(values) - len(form) + 1):
            part = values[left:left + len(form)]
            chart = extend(({}, {}), zip(form, part))
            if chart is not None:
                windows.append(Window(body, left, part, chart))
    return windows


def chart_key(chart, common):
    return tuple(chart[token] for token in common)


def salutation_join(windows, heads):
    cp = sorted(set(heads[0]) & set(heads[1]))
    cpc = sorted(set(heads[0] + heads[1]) & set(heads[2]))
    by_cp = defaultdict(list)
    by_cpc = defaultdict(list)
    for w in windows[1]:
        by_cp[chart_key(w.chart[0], cp)].append(w)
    for w in windows[2]:
        by_cpc[chart_key(w.chart[0], cpc)].append(w)
    count_pairs = 0
    trained = []
    for first in windows[0]:
        for second in by_cp[chart_key(first.chart[0], cp)]:
            if first.body == second.body:
                continue
            joined = extend(first.chart, second.chart[0].items())
            if joined is None:
                continue
            count_pairs += 1
            for third in by_cpc[chart_key(joined[0], cpc)]:
                if third.body in (first.body, second.body):
                    continue
                complete = extend(joined, third.chart[0].items())
                if complete is not None:
                    trained.append(((first, second, third), complete))
    return count_pairs, trained


def layout(heads, tails):
    return tuple(w.body for w in heads), tuple(w.left for w in heads), tuple(w.left for w in tails)


def free_scan(bodies, heads=HEADS, tails=TAILS, cache=None):
    if cache is None:
        cache = {}, {}
    window_cache, join_cache = cache
    for form in heads + tails:
        if form not in window_cache:
            window_cache[form] = local_windows(bodies, form)
    head_windows = [window_cache[field] for field in heads]
    if heads not in join_cache:
        join_cache[heads] = salutation_join(head_windows, heads)
    pair_count, trained = join_cache[heads]
    locks = forecasts(heads, tails)
    quotas = all(len(locks[k]) >= 3 and len({t for _, t in locks[k]}) >= 2 for k in (0, 2))
    tail_windows = [window_cache[field] for field in tails]
    tail_indexes = [defaultdict(list) for _ in tails]
    locked = [0] * len(ORDERS)
    layouts = [[] for _ in ORDERS]
    candidates = [{} for _ in ORDERS]
    if quotas and trained:
        for k, windows in enumerate(tail_windows):
            for w in windows:
                key = w.body, tuple(w.values[i] for i, _ in locks[k])
                tail_indexes[k][key].append(w)
        for opening, chart in trained:
            for q, order in enumerate(ORDERS):
                tail_menu = []
                for rank, (formula, head) in enumerate(zip(order, opening)):
                    key = head.body, tuple(chart[0][token] for _, token in locks[formula])
                    hits = tail_indexes[formula].get(key, ())
                    tail_menu.append(tuple(w for w in hits if w.left >= head.left + len(heads[rank])))
                locked[q] += math.prod(map(len, tail_menu))
                for ending in itertools.product(*tail_menu):
                    merged = extend(chart, itertools.chain.from_iterable(w.chart[0].items() for w in ending))
                    if merged is None:
                        continue
                    ids, starts, ends = layout(opening, ending)
                    layouts[q].append((ids, starts, ends))
                    mask = sum(1 << body for body in ids)
                    candidates[q][ids, tuple(sorted(merged[0].items()))] = ((ids, starts, ends), merged, mask)
    selected = [packing(list(options.values())) for options in candidates]
    return {
        "head_hits": [len(windows) for windows in head_windows],
        "tail_hits": [len(windows) for windows in tail_windows],
        "head_pairs": pair_count,
        "trained": sorted(tuple((w.body, w.left) for w in opening) for opening, _ in trained),
        "locked_layout_counts": locked,
        "layouts": [sorted(group) for group in layouts],
        "packing": selected,
        "scores": tuple(map(len, selected)),
    }


def location_counts(lengths, heads=HEADS, tails=TAILS):
    menu = []
    for order in ORDERS:
        subtotal = 0
        for selection in itertools.permutations(lengths, 3):
            excess = [length - len(head) - len(tails[k])
                      for length, head, k in zip(selection, heads, order)]
            subtotal += math.prod((z + 1) * (z + 2) // 2 for z in excess)
        menu.append(subtotal)
    return menu


def make_free_plant(rng, mode, layout_index, order, heads=HEADS, tails=TAILS, min_gap=0):
    if mode == "split_fields":
        inventories = [set().union(*heads), set().union(*tails)]
    elif mode == "split_ranks":
        inventories = [set(head + tail) for head, tail in zip(heads, tails)]
    else:
        inventories = [set().union(*heads, *tails)]
    available = [i for i in range(83) if i != 66]
    rng.shuffle(available)
    charts = []
    for inv in inventories:
        charts.append(dict(zip(sorted(inv), available[:len(inv)])))
        del available[:len(inv)]
    if mode == "split_shared_labels":
        labels = list(charts[0].values())
        rng.shuffle(labels)
        charts.append(dict(zip(charts[0], labels)))
    ranks = list(range(3)) * 3
    rng.shuffle(ranks)
    bodies = []
    plant = []
    replayed = 0
    for length, rank in zip(LENGTHS, ranks):
        head, tail = heads[rank], tails[order[rank]]
        if layout_index == 0:
            left, right = 1, 1 + len(head)
        elif layout_index == 1:
            right = length - len(tail)
            left = right - len(head)
        else:
            pairs = [(left, right) for left in range(1, length - len(head) - len(tail) - min_gap + 1)
                     for right in range(left + len(head) + min_gap, length - len(tail) + 1)]
            left, right = rng.choice(pairs)
        body = [66]
        for _ in range(1, length):
            body.append(rng.choice([g for g in available if g != body[-1]]))
        head_chart = charts[rank] if mode == "split_ranks" else charts[0]
        tail_chart = charts[1] if mode in ("split_fields", "split_shared_labels") else head_chart
        body[left:left + len(head)] = list(map(head_chart.__getitem__, head))
        body[right:right + len(tail)] = list(map(tail_chart.__getitem__, tail))
        assert all(a != b for a, b in zip(body, body[1:]))
        replayed += plant_fields(body, left, length - right - len(tail), head, tail, head_chart, tail_chart)
        bodies.append(tuple(body))
        plant.append((rank, left, right))
    return tuple(bodies), plant, replayed


def conditional_null(eyes, rng):
    out = []
    fixed_count = 0
    changed = 0
    possible = 0
    for body in eyes:
        fixed = set(body[:25])
        labels = sorted(set(range(83)) - fixed)
        targets = labels[:]
        rng.shuffle(targets)
        mapping = dict(zip(labels, targets))
        relabelled = tuple(mapping.get(symbol, symbol) for symbol in body)
        assert relabelled[:25] == body[:25]
        assert sorted(map(body.count, set(body))) == sorted(map(relabelled.count, set(relabelled)))
        out.append(relabelled)
        fixed_count += len(fixed)
        changed += sum(a != b for a, b in zip(body, relabelled))
        possible += sum(g not in fixed for g in body)
    return tuple(out), (changed, possible, fixed_count)


def test_packet(bodies, heads, tails):
    record = free_scan(bodies, heads, tails)
    verify_free(bodies, heads, tails, record)
    return record


def main():
    begun = time.process_time()
    rng = random.Random(SEED + 2)
    controls = defaultdict(list)
    for mode, count in (("shared", 24), ("split_fields", 6), ("split_ranks", 6), ("wrong_order", 24)):
        for i in range(count):
            order_id = 1 + i % (len(ORDERS) - 1) if mode == "wrong_order" else 0
            bodies, placement, replayed = make_free_plant(rng, mode, i, ORDERS[order_id])
            result = test_packet(bodies, HEADS, TAILS)
            true_layouts = set()
            families = [[b for b, (rank, _, _) in enumerate(placement) if rank == r] for r in range(3)]
            for ids in itertools.product(*families):
                true_layouts.add((ids, tuple(placement[b][1] for b in ids),
                                  tuple(placement[b][2] for b in ids)))
            controls[mode].append({
                "injected_order_id": order_id, "injected_locations": placement,
                "scores": result["scores"], "call": call(result["scores"]),
                "injected_chart_cells_replayed": replayed,
                "injected_layouts": len(true_layouts.intersection(result["layouts"][order_id])),
                "head_triples": len(result["trained"]),
            })
    after_control = time.process_time()
    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    eye = test_packet(eyes, HEADS, TAILS)
    after_eye = time.process_time()
    rng = random.Random(SEED + 3)
    null = []
    for _ in range(399):
        packet, mobility = conditional_null(eyes, rng)
        record = test_packet(packet, HEADS, TAILS)
        null.append([max(record["scores"]), len(record["trained"]), *mobility])
    calibrated = (
        sum(p["call"] == 0 for p in controls["shared"]) >= 18
        and all(p["call"] is None for group in ("split_fields", "split_ranks") for p in controls[group])
        and sum(p["call"] == 0 for p in controls["wrong_order"]) <= 2
    )
    numerator = 1 + sum(row[0] >= eye["scores"][0] for row in null)
    result = {
        "body_names": BODY_NAMES,
        "layout_count_by_order": location_counts(LENGTHS),
        "synthetic_seed": SEED + 2,
        "null_seed": SEED + 3,
        "calibrated": calibrated,
        "eye": eye,
        "controls": controls,
        "null_columns": ["max_packing", "head_triples", "changed_cells", "mutable_cells", "fixed_labels"],
        "null": null,
        "p_numerator_denominator": [numerator, 1 + len(null)],
        "cpu_seconds": {
            "controls_and_replay": after_control - begun,
            "eye_and_replay": after_eye - after_control,
            "null_and_replay": time.process_time() - after_eye,
        },
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    takeaway = {key: result[key] for key in ("layout_count_by_order", "calibrated", "p_numerator_denominator",
                                             "cpu_seconds")}
    takeaway["eye"] = {key: len(value) if key == "trained" else value
                        for key, value in eye.items() if key != "layouts"}
    print(json.dumps(takeaway))


if __name__ == "__main__":
    main()
