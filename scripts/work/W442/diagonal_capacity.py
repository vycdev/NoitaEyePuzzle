"""Attainable diagonal score bound on the only exposed transfer panel."""

import argparse
import json
import math
import time
from collections import Counter
from dataclasses import replace
from fractions import Fraction

from capacity import solver
from replay import RESULTS, Sampler, independent_panels, write
from replay_followups import prepare

ASSIGNMENT_LIMIT = 3_000_000
WITNESS_LIMIT = 64
DRAWS = 19999


class Cap(Exception):
    pass


def representation(records):
    base = math.lcm(*(Fraction(expectation).denominator for _, _, _, _, expectation, _ in records))
    contacts = sorted((i, j, 5 ** (2 - d), 5 ** (2 - e), int(Fraction(prob) * base))
                      for i, j, d, e, prob, _ in records)
    return contacts, base


def direct_score(tape, contacts, unit):
    count, votes, bias = 0, 0, 0
    for i, j, place_a, place_b, offset in contacts:
        a, b = tape[i], tape[j]
        if a != b:
            votes += 1
            count += a // place_a % 5 == b // place_b % 5
            bias += offset
    if not votes:
        return None, count
    return Fraction(count * unit - bias, votes * unit), count


def enumerate_margins(panel, contacts, unit):
    roles = Counter(i for a, b, *_ in contacts for i in (a, b))
    slots = set(roles)
    site_bucket = {j: k for k, ix in enumerate(panel.buckets) for j in ix}
    left = [Counter(panel.tape[j] for j in ix) for ix in panel.buckets]
    order = sorted(slots, key=lambda j: (len(left[site_bucket[j]]), -roles[j], j))
    where = {i: n for n, i in enumerate(order)}
    touch = [[] for _ in order]
    for i, j, place_a, place_b, b in contacts:
        a, d = where[i], where[j]
        if a > d:
            touch[a].append((d, place_a, place_b, b))
        else:
            touch[d].append((a, place_b, place_a, b))
    options = [sorted(left[site_bucket[i]]) for i in order]
    residual = [left[site_bucket[i]] for i in order]
    chosen = [None] * len(order)
    leaves, best_numerator, best_votes, max_hits, ties = 0, -unit, 1, 0, 0
    finalists = []

    def step(p, hits, votes, bias):
        nonlocal leaves, best_numerator, best_votes, max_hits, ties, finalists
        if p == len(order):
            leaves += 1
            if leaves > ASSIGNMENT_LIMIT:
                raise Cap
            max_hits = max(max_hits, hits)
            if not votes:
                return
            numerator = unit * hits - bias
            delta = numerator * best_votes - best_numerator * votes
            if delta > 0:
                best_numerator, best_votes, ties, finalists = numerator, votes, 0, []
            if delta >= 0:
                ties += 1
                if len(finalists) < WITNESS_LIMIT:
                    finalists.append(chosen[:])
            return
        pool = residual[p]
        linked = touch[p]
        for x in options[p]:
            if pool[x] == 0:
                continue
            pool[x] -= 1
            chosen[p] = x
            nh, nv, nb = hits, votes, bias
            for other, place_here, place_there, probability in linked:
                y = chosen[other]
                if x != y:
                    nh += x // place_here % 5 == y // place_there % 5
                    nv += 1
                    nb += probability
            step(p + 1, nh, nv, nb)
            pool[x] += 1

    capped = False
    try:
        step(0, 0, 0, 0)
    except Cap:
        capped = True
    upper = Fraction(best_numerator, best_votes * unit)
    return order, finalists, min(leaves, ASSIGNMENT_LIMIT), capped, upper, max_hits, ties


def complete(panel, order, values):
    pinned = dict(zip(order, values))
    tape = panel.tape[:]
    groups = []
    for group in panel.buckets:
        original = Counter(tape[j] for j in group)
        remaining = []
        for j in group:
            if j in pinned:
                original[pinned[j]] -= 1
                assert original[pinned[j]] >= 0
                tape[j] = pinned[j]
            else:
                remaining.append(j)
        for j, v in zip(remaining, sorted(original.elements())):
            tape[j] = v
        if remaining:
            groups.append(remaining)
    alter = replace(panel, tape=tape, mask=panel.mask | set(order), buckets=groups)
    return solver(alter, groups, (), adjacency=True)


def audit(panel, contacts, unit, upper, score):
    tape = score["witness"]
    assert direct_score(tape, contacts, unit)[0] == upper
    assert all(tape[i] == panel.tape[i] for i in panel.mask)
    assert all(a != b for a, b in zip(tape, tape[1:]))
    assert all(Counter(tape[i] for i in ix) == Counter(panel.tape[i] for i in ix) for ix in panel.buckets)


def main(utc):
    started = time.perf_counter()
    eye = json.loads((RESULTS / "eye.json").read_bytes())
    original = json.loads((RESULTS / "followups.json").read_bytes())
    panels = independent_panels(eye)[0]
    halves, graphs, _ = prepare(panels, original)
    assert [len(graph) for graph in graphs[6:]] == [10, 0, 0]
    contacts, unit = representation(graphs[6])
    order, finalists, leaves, capped, score, maximum_hits, ties = enumerate_margins(halves[6], contacts, unit)
    results = []
    for labels in finalists:
        proof = complete(halves[6], order, labels)
        if proof["status"] == "feasible":
            audit(halves[6], contacts, unit, score, proof)
        results.append(proof)
    refs = []
    for panel, seed in zip((panels[6], halves[6]), (44220001, 44220002)):
        rng = Sampler([panel], seed)
        values = [direct_score(rng.get(0, panel, audit=i % 193 == 0), contacts, unit)[0] for i in range(DRAWS)]
        assert None not in values
        hit = sum(x >= score for x in values)
        refs.append({"seed": seed, "draws": DRAWS, "proposed_accepted": rng.attempts[0],
                     "inclusive_tail_extreme": float(Fraction(hit + 1, DRAWS + 1)), "hits": hit,
                     "observed_max": str(max(values))})
    report = {"utc": utc, "endpoint_assignments": leaves, "capped": capped,
              "sites": order, "max_margin_score": str(score), "max_margin_hit_count": maximum_hits,
              "tied_margin_assignments": ties,
              "feasible_maximizers_checked": sum(r["status"] == "feasible" for r in results),
              "completion_results": results, "references": refs}
    write("diagonal_capacity", report, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
