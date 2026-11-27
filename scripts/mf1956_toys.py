"""Exhaust the small physical keys independently of the Separator SAT clauses."""
from collections import Counter
from itertools import combinations, permutations
from math import factorial
from random import Random
from time import process_time

from cd1917_intake import encode
from fm1577_common import decrypt
from ra1941_model import derangement


def legal_moves(n, width, arcs):
    given = dict(arcs)
    mandatory = {v for d, s in arcs if d != s for v in (d, s)}
    optional = sorted(set(range(n)) - mandatory - {d for d, s in arcs if d == s})
    for extra in combinations(optional, width - len(mandatory)):
        support = sorted(mandatory.union(extra))
        dest = [d for d in support if d not in given]
        source = set(support) - set(given.values())
        row = list(range(n))
        for d in support:
            if d in given:
                row[d] = given[d]
        for values in permutations(source):
            if any(d == s for d, s in zip(dest, values, strict=True)):
                continue
            for d, s in zip(dest, values, strict=True):
                row[d] = s
            yield tuple(row)


def exhaustive(case):
    """Bind initial positions on first physical observation; count unused glyph lifts."""
    n, sites = case["n"], case["sites"]
    cipher = case["ciphertext"]
    seen = set()
    events = []
    # Deliberately replay repeated openings again. Matching a known glyph
    # on a deterministic deck forces the same read without using a SAT trie.
    for line in cipher:
        for j, glyph in enumerate(line):
            events.append((j == 0, glyph))
            seen.add(glyph)
    initial = tuple(range(n))
    grade = {p: a for a, p in enumerate(sites)}
    lift = factorial(n - len(seen))
    observed = [None] * n
    labels = [None] * len(events)
    classes = Counter()
    moves = 0

    def walk(i, deck, used):
        if i == len(events):
            classes[tuple(labels)] += lift
            return
        first, glyph = events[i]
        if first:
            deck = initial
        loc = observed[glyph]
        if loc is not None:
            read = deck.index(loc)
            if read not in grade:
                return
            label = grade[read]
            labels[i] = label
            walk(i + 1, tuple(deck[p] for p in pulls[label == len(sites) - 1]), used)
        else:
            for label, p in enumerate(sites):
                pos = deck[p]
                if used >> pos & 1:
                    continue
                observed[glyph] = pos
                labels[i] = label
                pull = pulls[label == len(sites) - 1]
                walk(i + 1, tuple(deck[s] for s in pull), used | (1 << pos))
            observed[glyph] = None

    for move in legal_moves(n, case["width"], case["move"]):
        pulls = (tuple(range(1, n)) + (0,), tuple((s + 1) % n for s in move))
        walk(0, initial, 0)
        moves += 1
    return classes, moves


def make_toy(index):
    seed = 19560000 + index
    rng = Random(seed)
    n = 11 + index % 7
    a = min(n // 2, 4 + (index // 3) % 3)
    width = 3 + (index // 7) % 3
    sites = sorted(p * 2 for p in rng.sample(range(n // 2), a))
    rng.shuffle(sites)
    q = rng.sample(range(n), n)
    support = rng.sample(range(n), width)
    move = derangement(rng, support)[:n]
    kind = ("long", "keyless", "ambiguous", "long", "keyless", "long")[index % 6]
    supplied = width if index % 6 in (2, 5) else (
        0 if width == 3 and n <= 12 else width - 2)
    if kind == "ambiguous":
        supplied = width if index % 12 == 2 else width - 1
    chosen = rng.sample(support, supplied)
    rows = [list(range(n))] * (a - 1) + [move]
    if kind == "ambiguous":
        # Few observed glyphs leave both replay-class and permutation ambiguity.
        opening = [rng.randrange(a) for _ in range(2)]
        plain = [opening + [j] for j in range(3)]
    else:
        opening = [rng.randrange(a) for _ in range(3)]
        plain = [opening + [j] + [rng.randrange(a) for _ in range(21)] for j in range(3)]
    cipher = encode(sites, q, rows, plain)
    if kind == "keyless":
        # a+1 distinct children of one common opening cannot share these sites.
        prefix = cipher[0][:3]
        cipher = [prefix + [g] for g in rng.sample(range(n), a + 1)]
    case = dict(n=n, width=width, sites=sites, move=sorted((s, move[s]) for s in chosen),
                ciphertext=cipher)
    return case, seed, kind


def validate(builder, solve, checkpoint):
    trials = []
    for index in range(24):
        started = process_time()
        case, seed, kind = make_toy(index)
        expected, moves = exhaustive(case)
        oracle_cpu = process_time() - started
        model = builder(case)
        actual = Counter()
        observed = {g for line in case["ciphertext"] for g in line}
        lift = factorial(case["n"] - len(observed))
        while key := solve(model):
            q, row, plain = key
            rows = [list(range(case["n"]))] * (len(case["sites"]) - 1) + [row]
            assert decrypt(case["ciphertext"], q, rows, case["sites"]) == plain
            assert encode(case["sites"], q, rows, plain) == case["ciphertext"]
            actual[tuple(x for line in plain for x in line)] += lift
            model.block_key(q, row, observed)
        model.solver.delete()
        assert actual == expected, (index, len(actual), len(expected), sum(actual.values()),
                                    sum(expected.values()))
        trials.append(dict(seed=seed, kind=kind, n=case["n"], a=len(case["sites"]),
                           width=case["width"], supplied_arcs=len(case["move"]),
                           candidates_moves=moves, total_keys=sum(actual.values()),
                           replay_classes=len(actual), unattested_name_lifts=lift,
                           oracle_cpu_seconds=round(oracle_cpu, 6),
                           cpu_seconds=round(process_time() - started, 6)))
        checkpoint(trials)
    assert any(x["replay_classes"] == 0 for x in trials)
    assert any(x["replay_classes"] > 1 for x in trials)
    return trials
