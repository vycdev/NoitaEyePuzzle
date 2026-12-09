"""Enumerate the conditional null and selection distribution on a tiny case."""

import argparse
import time
from collections import Counter
from fractions import Fraction
from itertools import permutations, product

from screen import Rule, make_panel, triangles, write

# Both examples have one native row pair and one protected interior cell.
TAPES = ([66, 1, 0, 5, 0, 25, 5, 26, 25], [66, 6, 25, 1, 25, 5, 1, 26, 5])
FIXED = {0, 3}


def packed(tape):
    """Build the tiny geometry directly with the same published grid form."""
    physical = triangles([[0] * 14, [0] * 13])
    assert len(physical) == len(tape)
    for cell, label in zip(physical, tape):
        cell["value"] = label
    return physical


def count_ref(tape):
    count = [0, 0, 0]
    for a in range(len(tape) - 1):
        if a in FIXED or a + 1 in FIXED:
            continue
        x, y = (f"{v // 25}{v // 5 % 5}{v % 5}" for v in tape[a:a + 2])
        for r, col in enumerate((1, 2, 0) if a % 2 == 0 else (0, 2, 1)):
            count[r] += x[col] == y[col]
    return tuple(count)


def concrete(tape, labelled):
    parts = tuple(tuple(i for i in range(k, len(tape), 2) if i not in FIXED)
                  for k in (0, 1))
    assignments = []
    for ix in parts:
        source = [tape[i] for i in ix]
        choices = list(permutations(source))
        assignments.append(choices if labelled else sorted(set(choices)))
    scores = Counter()
    legal = Counter()
    for parts_here in product(*assignments):
        here = list(tape)
        for group, values in zip(parts, parts_here):
            for i, v in zip(group, values):
                here[i] = v
        if not any(a == b for a, b in zip(here[1:], here)):
            legal[tuple(here)] += 1
            scores[count_ref(here)] += 1
    return legal, scores, len(assignments[0]) * len(assignments[1])


def main(utc):
    started = time.perf_counter()
    score_distributions, details, denominators, expectations = [], [], [], []
    for i, tape in enumerate(TAPES):
        panel = make_panel("toy", packed(tape), set())
        panel.protected = FIXED
        panel.buckets = [[j for j in range(q, len(tape), 2) if j not in FIXED] for q in (0, 1)]
        panel.buckets_at = {j: group for group in panel.buckets for j in group}
        contacts = []
        for j in range(len(tape) - 1):
            if j in FIXED or j + 1 in FIXED:
                continue
            cols = (1, 2, 0) if j % 2 == 0 else (0, 2, 1)
            contacts.append((j, j + 1, ["up", "down"][j % 2], tuple((q, q) for q in cols)))
        panel.contacts = contacts
        composition = [sum(row) for row in zip(*panel.expectations())]
        reference = [Fraction() for _ in range(3)]
        for a, b, _, cols in panel.contacts:
            pairs = [(x, y) for x, y in product(*(tuple(tape[j] for j in panel.buckets_at[i])
                                                 for i in (a, b))) if x != y]
            for rank, (axis, _) in enumerate(cols):
                base = 5 ** (2 - axis)
                reference[rank] += Fraction(sum(x // base % 5 == y // base % 5 for x, y in pairs),
                                            len(pairs))
        assert reference == composition
        expectations.append(reference)
        denominators.append([len(contacts)] * 3)
        legal_labelled, score_labelled, total_labelled = concrete(tape, True)
        legal_unique, score_unique, total_unique = concrete(tape, False)
        assert len(legal_unique) < total_unique and set(legal_unique) == set(legal_labelled)
        weights = set(legal_labelled.values())
        weight, = weights
        assert weight > 1 and score_labelled == {k: weight * v for k, v in score_unique.items()}
        for wire in legal_unique:
            assert tuple(panel.count(wire)) == count_ref(wire)
            assert all(wire[j] == tape[j] for j in FIXED)
        score_distributions.append(score_unique)
        moments = [sum(Fraction(row[r] * n, len(legal_unique)) for row, n in score_unique.items())
                   for r in range(3)]
        details.append({"panel": i, "distinct_proposals": total_unique,
                        "labelled_proposals": total_labelled, "distinct_legal": len(legal_unique),
                        "labelled_legal": sum(legal_labelled.values()), "constant_multiplicity": weight,
                        "composition_mean": list(map(str, reference)), "exact_legal_mean": list(map(str, moments))})
    rule = Rule(expectations, denominators)
    transfer = Counter()
    selectors = Counter()
    observed = None
    observed_tail = None
    for (a, na), (b, nb) in product(*(list(d.items()) for d in score_distributions)):
        ref = [[(n - mu) / exposure for n, mu, exposure in zip(row, exp, sizes)]
               for row, exp, sizes in zip((a, b), expectations, denominators)]
        r = sorted(range(3), key=lambda k: (-ref[0][k], k))[0]
        s, aa, bb = rule.pick(a, b)
        assert s == r
        assert (aa > 0) == (ref[0][r] > 0)
        assert (bb > 0) == (ref[1][r] > 0)
        selectors[r + 1] += na * nb
        transfer[ref[1][r], bb] += na * nb
        if (a, b) == tuple(map(count_ref, TAPES)):
            observed, observed_tail = ref[1][r], bb
    assert len(selectors) >= 2
    total = sum(transfer.values())
    assert total == details[0]["distinct_legal"] * details[1]["distinct_legal"]
    for first, later in product(transfer, repeat=2):
        assert (first[0] >= later[0]) == (first[1] >= later[1])
    hits = sum(n for (frac, _), n in transfer.items() if frac >= observed)
    hits_from_rule = sum(n for (_, scaled), n in transfer.items() if scaled >= observed_tail)
    assert hits == hits_from_rule
    tail = Fraction(hits, total)
    for cutoff in (Fraction(1, 20), Fraction(1, 10), Fraction(1, 2)):
        false = sum(n for (row, _), n in transfer.items()
                    if Fraction(sum(m for (v, _), m in transfer.items() if v >= row), total) <= cutoff)
        assert Fraction(false, total) <= cutoff
    write("tiny", {"utc": utc, "panels": details, "legal_twin_assignments": total,
                   "selector_histogram": dict(selectors), "transfer_levels": len(transfer),
                   "observed_exact_tail": str(tail)}, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
