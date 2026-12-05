#!/usr/bin/env python3
"""Use only the three shared-word constraints after the repeated-window test."""

import itertools
import json
import random
import time
from collections import defaultdict

from free import conditional_null, make_free_plant
from replay import physical_eyes
from replicated import case_source, choose_source, field_pool, repeats
from replicated_replay import expand, pair_catalogue, rows
from screen import BODY_NAMES, INPUT, ORDERS, ROOT, SEED, load_eyes


OUT = ROOT / "results/work/W320"
SHARED_WORDS = {"PATER", "VESTRAM", "DEPRECAMUR"}


def primary_positions(bodies, source):
    widths = {len(form.tokens) for group in source for form in group}
    windows = repeats(bodies, sorted(widths))
    result = []
    for r, group in enumerate(source):
        bag = defaultdict(lambda: defaultdict(set))
        tail = r >= 3
        for field in field_pool(windows, group, tail):
            ids, positions = tuple(zip(*field.places))
            key = tuple(sorted(field.keys.items()))
            if not tail:
                positions = tuple(left + len(field.form.tokens) for left in positions)
            bag[ids][key].add(positions)
        result.append(bag)
    return result


def reference_positions(bodies, source):
    widths = {len(form.tokens) for group in source for form in group}
    windows = pair_catalogue(bodies, sorted(widths))
    result = []
    for r, group in enumerate(source):
        tail = r >= 3
        bag = defaultdict(lambda: defaultdict(set))
        records = rows(windows, group, "late" if tail else "early")
        for ids, fields in records.items():
            for field in fields:
                image = dict(field.pairs)
                key = tuple((word, (mode, bytes(image[t] for t in expand(word, mode))))
                            for word, mode in field.modes if word in SHARED_WORDS)
                if tail:
                    places = field.locations
                else:
                    places = tuple(left + len(field.tokens) for left in field.locations)
                bag[ids][key].add(places)
        result.append(bag)
    return result


def frontier(points, head):
    # Sort by the first coordinate in the preferred direction, then retain
    # only improvements in the second coordinate.
    remaining = []
    best = None
    for x, y in sorted(points, reverse=not head):
        improves = best is None or (y < best if head else y > best)
        if improves:
            remaining.append((x, y))
            best = y
    return remaining


def role_keys(parts, use_frontier):
    heads = parts[:3]
    tails = parts[3:]
    result = []
    for head in heads:
        row = []
        for tail in tails:
            by_ids = {}
            for ids in head.keys() & tail.keys():
                early = {key: frontier(pos, True) if use_frontier else pos for key, pos in head[ids].items()}
                late = {key: frontier(pos, False) if use_frontier else pos for key, pos in tail[ids].items()}
                options = {
                    tuple(sorted(h_key + t_key)) for h_key, t_key in itertools.product(early, late)
                    if any(x <= u and y <= v for (x, y), (u, v) in itertools.product(early[h_key], late[t_key]))
                }
                if options:
                    by_ids[ids] = options
            row.append(by_ids)
        result.append(row)
    return result


def matches(options):
    first, second, third = [tuple(dict(sig) for sig in group) for group in options]
    common01 = first[0].keys() & second[0].keys()
    common02 = first[0].keys() & third[0].keys()
    common12 = second[0].keys() & third[0].keys()
    common01 = sorted(common01)
    common02 = sorted(common02)
    common12 = sorted(common12)
    second_by_key = defaultdict(list)

    def values(signature, words):
        return tuple(signature[word] for word in words)

    for s in second:
        second_by_key[values(s, common01)].append(values(s, common12))
    accepted = {values(t, common02 + common12) for t in third}
    for f in first:
        pre = values(f, common02)
        if any(pre + key in accepted for key in second_by_key[values(f, common01)]):
            return True
    return False


def reference_matches(options):
    from_keys = [tuple(frozenset(sig) for sig in group) for group in options]
    # Join the smallest two domains first and project to slots used by the third role.
    from_keys.sort(key=len)
    first, second, third = from_keys
    target_words = {word for word, _ in third[0]}
    admissible = defaultdict(set)
    for evidence in third:
        words = frozenset(word for word, _ in evidence)
        for width in range(len(words) + 1):
            for subset in itertools.combinations(evidence, width):
                admissible[frozenset(word for word, _ in subset)].add(frozenset(subset))
    for a, b in itertools.product(first, second):
        combined = a | b
        if len(combined) != len({word for word, _ in combined}):
            continue
        projection = frozenset((word, key) for word, key in combined if word in target_words)
        if projection in admissible[frozenset(word for word, _ in projection)]:
            return True
    return False


def test(bodies, source):
    main = role_keys(primary_positions(bodies, source), use_frontier=True)
    alternate = role_keys(reference_positions(bodies, source), use_frontier=False)
    assert main == alternate
    census = []
    for order in ORDERS:
        domains = [main[r][k] for r, k in enumerate(order)]
        passed = []
        for ids in itertools.product(*domains):
            if len(set().union(*ids)) != 6:
                continue
            options = [domain[pair] for domain, pair in zip(domains, ids)]
            survives = matches(options)
            assert survives == reference_matches(options)
            if survives:
                passed.append(ids)
        census.append(sorted(passed))
    return census


def write(name, result):
    (OUT / name).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


def main():
    begun = time.process_time()
    source = case_source()
    rng = random.Random(SEED + 14)
    controls = []
    for i in range(24):
        _, forms = choose_source(rng)
        order_id = i % len(ORDERS)
        packet, _, cells = make_free_plant(rng, "shared", i + 2, ORDERS[order_id],
                                           forms[:3], forms[3:], min_gap=1)
        census = test(packet, source)
        assert census[order_id]
        controls.append({"order_id": order_id, "counts": list(map(len, census)), "field_cells": cells})
    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    eye = test(eyes, source)
    examined = time.process_time() - begun
    write("anchors_eye.json", {"body_names": BODY_NAMES, "eye": eye, "controls": controls,
                              "cpu_seconds": examined})
    print(json.dumps({"eye_counts": list(map(len, eye)), "controls": len(controls),
                      "eye_and_control_cpu_seconds": examined}), flush=True)
    rng = random.Random(SEED + 15)
    null = []
    for _ in range(399):
        packet, mobility = conditional_null(eyes, rng)
        null.append([max(map(len, test(packet, source))), *mobility])
    write("anchors_null.json", {"max_counts_and_mobility": null,
                                "cpu_seconds": time.process_time() - begun - examined})
    print(json.dumps({"null_positive": sum(row[0] > 0 for row in null),
                      "total_cpu_seconds": time.process_time() - begun}), flush=True)


if __name__ == "__main__":
    main()
