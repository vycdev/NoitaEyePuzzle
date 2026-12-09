"""Exact null means for W442, with joint no-doubles conditioning."""

import argparse
import json
import math
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product

from followups import construct
from screen import DIGITS, MESSAGES, NAMES, Panel, aggregate, groups, load, make_rule, write

SAFE = -1
ZERO = (0, 0, 0)
STATE_LIMIT = 500_000
DRAWS = 9999
TOYS = 64


class StateLimit(Exception):
    pass


def label_domains(panel):
    domains = [(value,) for value in panel.labels]
    for group in panel.buckets:
        values = tuple(panel.labels[i] for i in group)
        for k in group:
            domains[k] = values
    return domains


def collision_labels(domains, row_ids, across):
    """Include boundary matches only when composing native row pairs."""
    marked = {r: set() for r in row_ids}
    for i, (a, b) in enumerate(zip(domains, domains[1:])):
        r, s = row_ids[i:i + 2]
        if across or r == s:
            common = set(a).intersection(b)
            marked[r].update(common)
            marked[s].update(common)
    return marked


def compress_domains(domains, row_ids, marked, protected):
    out = []
    for i, (domain, row) in enumerate(zip(domains, row_ids)):
        values = defaultdict(list)
        for value in domain:
            category = value if i in protected or value in marked[row] else SAFE
            values[category].append(value)
        out.append(dict(values))
    return out


def agreement(domaine, domainb, roles):
    """Expected per-rank contact reward given these two labels or categories."""
    pairs = list(product(domaine, domainb))
    result = []
    for pair in roles:
        if pair is None:
            result.append(Fraction(0))
        else:
            d, e = pair
            result.append(Fraction(sum(DIGITS[x][d] == DIGITS[y][e] for x, y in pairs), len(pairs)))
    return tuple(result)


def site_rewards(domains, contacts):
    rational = {}
    unit = 1
    for i, j, _, roles in contacts:
        assert j == i + 1
        for a, b in product(domains[i], domains[j]):
            if a == b and a != SAFE:
                continue
            row = agreement(domains[i][a], domains[j][b], roles)
            rational[j, a, b] = row
            unit = math.lcm(unit, *(v.denominator for v in row))
    return {key: tuple(int(unit * v) for v in row) for key, row in rational.items()}, unit


def merge_one(out, key, ways, sums):
    old = out.get(key)
    out[key] = (ways, *sums) if old is None else tuple(a + b for a, b in zip(old, (ways, *sums)))


def row_table(positions, domains, buckets, rewards, budget):
    """Count legal labeled occurrence assignments by first and last category."""
    counts = []
    move = {}
    for bucket in buckets:
        if bucket[0] not in positions:
            continue
        choices = []
        for category, candidates in sorted(domains[bucket[0]].items()):
            choices.append((category, len(counts)))
            counts.append(len(candidates))
        for i in bucket:
            move[i] = choices
    for i in positions:
        if i not in move:
            category, = domains[i]
            move[i] = [(category, None)]
    explored = 0

    def options(i, remaining):
        for label, slot in move[i]:
            if slot is None:
                yield label, 1, remaining
            elif remaining[slot]:
                mass = remaining[slot]
                yield label, mass, remaining[:slot] + (mass - 1,) + remaining[slot + 1:]

    @lru_cache(maxsize=None)
    def walk(k, previous, remaining):
        nonlocal explored
        explored += 1
        if explored > budget:
            raise StateLimit
        if k == len(positions):
            assert not any(remaining)
            return {previous: (1, 0, 0, 0)}
        i = positions[k]
        totals = {}
        for label, mass, next_state in options(i, remaining):
            if label != SAFE and label == previous:
                continue
            delta = rewards.get((i, previous, label), ZERO)
            for last, (n, *v) in walk(k + 1, label, next_state).items():
                merge_one(totals, last, mass * n, (mass * (s + n * x) for s, x in zip(v, delta)))
        return totals

    ends = {}
    try:
        for first, mass, remaining in options(positions[0], tuple(counts)):
            for last, (n, *v) in walk(1, first, remaining).items():
                merge_one(ends, (first, last), mass * n, (mass * s for s in v))
    finally:
        walk.cache_clear()
    return ends, explored


def combine(row_tables, across):
    panels = {SAFE: (1, 0, 0, 0)}
    for layer in row_tables:
        current = {}
        for prior, (np, *sp) in panels.items():
            for (first, last), (nl, *sl) in layer.items():
                if across and prior != SAFE and prior == first:
                    continue
                sums = (np * b + nl * a for a, b in zip(sp, sl))
                merge_one(current, last, np * nl, sums)
        panels = current
    return aggregate(panels.values())


def exact(panel, row_ids, across, budget=STATE_LIMIT):
    possible = label_domains(panel)
    marked = collision_labels(possible, row_ids, across)
    domains = compress_domains(possible, row_ids, marked, panel.protected)
    rewards, unit = site_rewards(domains, panel.contacts)
    all_rows = defaultdict(list)
    for i, row in enumerate(row_ids):
        all_rows[row].append(i)
    tables, states = [], []
    for row in all_rows.values():
        table, work = row_table(row, domains, panel.buckets, rewards, budget)
        tables.append(table)
        states.append(work)
    n, *v = combine(tables, across)
    assert n > 0
    return {"legal_labelled": n,
            "all_labelled": math.prod(math.factorial(len(ix)) for ix in panel.buckets),
            "sums": [Fraction(value, unit) for value in v],
            "means": [Fraction(value, unit * n) for value in v],
            "memoized_states": states,
            "marked_label_counts": [len(marked[r]) for r in all_rows]}


def toy(i):
    rng = random.Random(44214100 + i)
    alphabet = (0, 1, 5, 6, 25, 30, 55, 66, 79)
    row_ids = [0] * 6 + [1] * 6
    labels = [66]
    for _ in range(len(row_ids) - 1):
        labels.append(rng.choice([v for v in alphabet if v != labels[-1]]))
    fixed = {0, i % 4 + 1, 7 + i % 5} if i % 3 else {0}
    buckets = defaultdict(list)
    for j, r in enumerate(row_ids):
        if j not in fixed:
            half = (j % 6) // 3 if i % 2 else 0
            buckets[r, j % 2, half].append(j)
    contacts = []
    for j in range(len(labels) - 1):
        if not (j in fixed or j + 1 in fixed or row_ids[j] != row_ids[j + 1]):
            ranks = (0, 2, 1) if j % 2 else (1, 2, 0)
            contacts.append((j, j + 1, "down" if j % 2 else "up", tuple((x, x) for x in ranks)))
    slots = list(buckets.values())
    return Panel("toy", labels, fixed, slots, contacts, {}, {i: ix for ix in slots for i in ix}), row_ids


def enumerate_direct(panel, row_ids, across):
    values = [[panel.labels[i] for i in group] for group in panel.buckets]
    count = 0
    sums = [0, 0, 0]
    for moves in product(*(permutations(v) for v in values)):
        tape = panel.labels[:]
        for slots, labels in zip(panel.buckets, moves):
            for i, v in zip(slots, labels):
                tape[i] = v
        valid = all(tape[i - 1] != tape[i] for i in range(1, len(tape))
                    if across or row_ids[i - 1] == row_ids[i])
        if valid:
            count += 1
            for j, k, _, roles in panel.contacts:
                for rank, (axis, _) in enumerate(roles):
                    place = (25, 5, 1)[axis]
                    sums[rank] += tape[j] // place % 5 == tape[k] // place % 5
    return count, sums


def exact_toys():
    stats = {"panels": TOYS, "arms_per_panel": 2, "assignments": 0, "boundaries_that_change_support": 0,
             "checked_mean_cells": TOYS * 2 * 3}
    for i in range(TOYS):
        panel, row_ids = toy(i)
        matched = []
        for boundary in (False, True):
            reference, sums = enumerate_direct(panel, row_ids, boundary)
            calculated = exact(panel, row_ids, boundary)
            assert reference == calculated["legal_labelled"]
            assert sums == calculated["sums"]
            stats["assignments"] += calculated["all_labelled"]
            matched.append(reference)
        stats["boundaries_that_change_support"] += matched[1] < matched[0]
    assert stats["boundaries_that_change_support"] > 0
    return stats


def zscore(obs, expected, sd):
    if sd:
        return (obs - expected) / sd
    assert obs == expected
    return 0.


def audit_mc(panels, calc, seed):
    rng = random.Random(seed)
    proposals = [[0, 0] for _ in panels]
    streams = [p.trials(rng, stat) for p, stat in zip(panels, proposals)]
    values = [[[0] * 3, [0] * 3] for _ in panels]
    group_values = [[[0] * 3, [0] * 3] for _ in range(2)]

    def update(stored, current):
        for k, count in enumerate(current):
            stored[0][k] += count
            stored[1][k] += count * count

    for _ in range(DRAWS):
        rows = [p.count(next(stream)) for p, stream in zip(panels, streams)]
        for stored, current in zip(values, rows):
            update(stored, current)
        for stored, current in zip(group_values, groups(rows)):
            update(stored, aggregate(current))

    def moments(stored, means):
        out = []
        for first, second, exact in zip(*stored, means):
            avg = Fraction(first, DRAWS)
            sd = math.sqrt(float((second - DRAWS * avg ** 2) / ((DRAWS - 1) * DRAWS)))
            out.append({"sample": float(avg), "se": sd,
                        "z": zscore(float(avg), float(exact), sd) if exact is not None else None})
        return out

    detailed = []
    for panel, proposed, stored, row in zip(panels, proposals, values, calc):
        if row is None:
            detailed.append({"panel": panel.name, "proposed_accepted": proposed, "capped": True})
            continue
        p = Fraction(row["legal_labelled"], row["all_labelled"])
        stop_se = math.sqrt(float(DRAWS * (1 - p) / p ** 2))
        detailed.append({"panel": panel.name, "proposed_accepted": proposed, "capped": False,
                         "exact_acceptance": str(p),
                         "proposal_z": zscore(proposed[0], float(DRAWS / p), stop_se),
                         "counts": moments(stored, row["means"])})
    by_group = [moments(stored, aggregate([x["means"] for x in xg]) if all(xg) else (None,) * 3)
                for stored, xg in zip(group_values, groups(calc))]
    return detailed, by_group


def run(utc):
    started = time.perf_counter()
    toy_receipt = exact_toys()
    panels = load()
    messages = json.loads(MESSAGES.read_bytes())["messages"]
    row_ids = [[t["row_pair"] for t in messages[n]["trigrams"]] for n in NAMES]
    half_panels = [construct(panel, messages[n]).half for panel, n in zip(panels, NAMES)]
    rule = make_rule(panels)
    observed = [aggregate([p.count(p.labels) for p in split]) for split in groups(panels)]
    arms = []
    for half, views in zip((False, True), (panels, half_panels)):
        calc = []
        for panel, ids in zip(views, row_ids):
            try:
                calc.append(exact(panel, ids, across=True))
            except StateLimit:
                calc.append(None)
        seed = 44214001 + half
        samples, stats = audit_mc(views, calc, seed)
        means = [aggregate([x["means"] for x in split]) if all(split) else None for split in groups(calc)]
        shifts = [None if row is None else [x - y for x, y in zip(row, baseline)]
                  for row, baseline in zip(means, rule.expected)]
        excess = [None if row is None else [float((k - mu) / n) for k, mu, n in zip(counts, row, sizes)]
                  for counts, row, sizes in zip(observed, means, rule.exposures)]
        print(f"half_row={half}: exact panel laws={sum(x is not None for x in calc)}/9", flush=True)
        arms.append({"half_row": half, "seed": seed, "panels": calc, "sample_panels": samples,
                     "exact_means": means, "shifts_from_composition": shifts,
                     "eye_descriptive_excess": excess, "sample_group_counts": stats})
    out = {"utc": utc, "state_limit": STATE_LIMIT, "draws_per_arm": DRAWS, "tiny": toy_receipt, "arms": arms}
    # Exact rationals are preserved as numerator/denominator strings.
    write("exact_conditioning", json.loads(json.dumps(out, default=str)), started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
