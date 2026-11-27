"""Compare every named replay class and full key count against physical enumeration."""
from collections import Counter
from math import factorial
from random import Random
from time import process_time

from cd1917_intake import encode
from cm1959_model import build
from fm1577_common import decrypt
from mf1956_toys import legal_moves, make_toy
from mf1956_worker import next_key
from ra1941_model import derangement


def toy(index):
    case, seed, kind = make_toy(index)
    rng = Random(seed + 300)
    n, width, sites = (case[x] for x in ("n", "width", "sites"))
    a = len(sites)
    q = rng.sample(range(n), n)
    support = rng.sample(range(n), width)
    row = derangement(rng, support)[:n]
    if index in (0, 1, 7, 13, 17):
        supplied = 0
    else:
        supplied = max(0, width - 2)
    arcs = sorted((d, row[d]) for d in rng.sample(support, supplied))
    common = [rng.randrange(a) for _ in range(2)]
    size = 4 if kind == "ambiguous" else 16 + index % 5
    word = [common + [j] + [rng.randrange(a) for _ in range(size - 3)] for j in range(3)]
    cipher = encode(sites, q, [list(range(n))] * (a - 1) + [row], word)
    k = (0, 2, 1, 5, 10, size)[index % 6]
    if kind == "keyless":
        # Keep the physical packets identical up to the common prefix, then
        # prescribe incompatible named reads at a shared cell.
        word[1][0] = (word[0][0] + 1) % a
    return dict(n=n, width=width, sites=sites, move=arcs, ciphertext=cipher,
                prefixes=[line[:k] for line in word]), seed, kind


def exhaustive(case):
    """Enumerate legal moves and physical reset bindings, with cribs as reader filters."""
    n, sites = case["n"], case["sites"]
    readers = {p: label for label, p in enumerate(sites)}
    space = len(sites) - 1
    glyphs = {g for line in case["ciphertext"] for g in line}
    lift = factorial(n - len(glyphs))
    events = []
    for line, prefix in zip(case["ciphertext"], case["prefixes"], strict=True):
        for clock, glyph in enumerate(line):
            events.append((clock == 0, glyph, prefix[clock] if clock < len(prefix) else None))
    root_by_glyph = {}
    root_by_label = {}
    for line, prefix in zip(case["ciphertext"], case["prefixes"], strict=True):
        if not prefix:
            continue
        glyph, label = line[0], prefix[0]
        if (root_by_glyph.setdefault(glyph, label) != label or
                root_by_label.setdefault(label, glyph) != glyph):
            return Counter(), sum(1 for _ in legal_moves(n, case["width"], case["move"]))
    reset = tuple(range(n))
    names = [None] * n
    chosen = [None] * len(events)
    classes = Counter()

    def visit(i, deck, occupied):
        if i == len(events):
            classes[tuple(chosen)] += lift
            return
        first, glyph, clue = events[i]
        if first:
            deck = reset
        card = names[glyph]
        if card is not None:
            label = readers.get(deck.index(card))
            if label is not None and (clue is None or label == clue):
                chosen[i] = label
                visit(i + 1, tuple(deck[p] for p in pulls[label == space]), occupied)
            return
        eligible = range(len(sites)) if clue is None else (clue,)
        for label in eligible:
            card = deck[sites[label]]
            if occupied >> card & 1:
                continue
            names[glyph] = card
            chosen[i] = label
            visit(i + 1, tuple(deck[p] for p in pulls[label == space]), occupied | (1 << card))
        names[glyph] = None

    moves = 0
    for move in legal_moves(n, case["width"], case["move"]):
        pulls = (tuple(range(1, n)) + (0,), tuple((s + 1) % n for s in move))
        visit(0, reset, 0)
        moves += 1
    return classes, moves


def matches(flat, case):
    offset = 0
    for glyphs, prefix in zip(case["ciphertext"], case["prefixes"], strict=True):
        if tuple(prefix) != flat[offset:offset + len(prefix)]:
            return False
        offset += len(glyphs)
    return True


def validate(checkpoint):
    trials = []
    for index in range(24):
        started = process_time()
        case, seed, kind = toy(index)
        expected, moves = exhaustive(case)
        oracle_cpu = process_time() - started
        model = build(case)
        actual = Counter()
        observed = {g for line in case["ciphertext"] for g in line}
        lift = factorial(case["n"] - len(observed))
        while key := next_key(model):
            q, row, plain = key
            rows = [list(range(case["n"]))] * (len(case["sites"]) - 1) + [row]
            flat = tuple(x for line in plain for x in line)
            assert matches(flat, case)
            assert sorted(q) == sorted(row) == list(range(case["n"]))
            assert sum(d != s for d, s in enumerate(row)) == case["width"]
            assert all(row[d] == s for d, s in case["move"])
            assert decrypt(case["ciphertext"], q, rows, case["sites"]) == plain
            assert encode(case["sites"], q, rows, plain) == case["ciphertext"]
            actual[flat] += lift
            model.block_key(q, row, observed)
        model.solver.delete()
        assert actual == expected, (index, len(actual), len(expected), sum(actual.values()),
                                    sum(expected.values()))
        trials.append(dict(seed=seed, kind=kind, n=case["n"], a=len(case["sites"]),
                           width=case["width"], supplied_arcs=len(case["move"]),
                           k=len(case["prefixes"][0]), full_k=len(case["ciphertext"][0]),
                           candidate_moves=moves, keys=sum(actual.values()),
                           replay_classes=len(actual), unobserved_glyph_lifts=lift,
                           oracle_cpu_seconds=round(oracle_cpu, 6),
                           cpu_seconds=round(process_time() - started, 6)))
        checkpoint(trials)
    assert {row["n"] for row in trials} == set(range(11, 18))
    assert {row["a"] for row in trials} == {4, 5, 6}
    assert {row["width"] for row in trials} == {3, 4, 5}
    assert any(row["replay_classes"] == 0 for row in trials)
    assert any(row["keys"] == 1 for row in trials)
    assert any(row["replay_classes"] > 1 for row in trials)
    return trials
