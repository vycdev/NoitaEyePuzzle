"""Brute force small reset paths and check twenty full-size planted keys."""

from itertools import permutations, product
from random import Random

from fm1577_common import encrypt
from ra1818_paths import extract, follows, prune, units
from ra1818_run import DEVELOPMENT, WIDTH, WORK, fresh, replay
from ra1818_search import Joint
from rp1598_clauses import restrict_rows
from sp1809_support import signature
from wd1806_oracle import inverse
from ft1578_runtime import read


def support_checks(packet, pull, anchors, width):
    n = packet["n"]
    push = [inverse(row) for row in pull]
    support = signature(pull, n)
    assert all(set(c) & support for c in anchors.clauses)
    assert all((anchors.arcs[x][p] >> dest) & 1
               for x, row in enumerate(push) for p, dest in enumerate(row))
    assert all(follows(w, push, n) for w in anchors.windows + anchors.short)
    fixed = units(packet, anchors, width)
    assert fixed is not None and fixed <= support
    return len(anchors.clauses), len(anchors.windows)


def known_checks():
    archived = [read(WORK / "inputs" / (tag + ".json")) for tag in DEVELOPMENT]
    rows = []
    for index in range(20):
        packet, key = fresh(archived[index % 4], 18180100 + index, exact_six=index < 10)
        packet["reset"] = key["q"]
        anchors = extract(packet)
        clauses, paths = support_checks(packet, key["T"], anchors, WIDTH)
        replay(packet, key, WIDTH)
        rows.append(dict(seed=18180100 + index, exact_six=index < 10, clauses=clauses, paths=paths))
    return rows


def single_touch_checks():
    """Exhaustively compare clean-path touch counts with literal movement."""
    n = 4
    moves = list(permutations(range(n)))
    counters = dict(windows=0, equal=0, equal_with_two_or_more=0, unequal=0)
    example = None
    for sequence in product(moves, repeat=3):
        for initial in range(n):
            position = initial
            for t, push in enumerate(sequence, 1):
                position = push[(position-1) % n]
                ending = position
                clean_pos = (initial-t) % n
                hits = sum(seq[(initial-j-1) % n] != (initial-j-1) % n
                           for j, seq in enumerate(sequence[:t]))
                counters["windows"] += 1
                if ending == clean_pos:
                    assert hits != 1
                    counters["equal"] += 1
                    if hits >= 2:
                        counters["equal_with_two_or_more"] += 1
                        if example is None:
                            example = dict(start=initial, rows=sequence[:t], end=ending, clean_touches=hits)
                else:
                    assert hits >= 1
                    counters["unequal"] += 1
                    phase = (ending + t) % n
                    for k in range(t+1):
                        assert any(seq[((initial if j < k else phase)-j-1) % n] !=
                                   ((initial if j < k else phase)-j-1) % n
                                   for j, seq in enumerate(sequence[:t]))
    assert example
    return dict(**counters, away_and_back=example)


def toy_checks():
    rng = Random(18180012)
    checks = accepted = decisions = 0
    for n, width in ((5, 2), (4, 3)):
        identity = list(range(n))
        moves = [list(row) for row in permutations(range(n))
                 if sum(i != v for i, v in enumerate(row)) <= width]
        for _ in range(6):
            q, sites = rng.sample(range(n), n), rng.sample(range(n), 3)
            text = [[1, 2, *rng.choices(range(3), k=4)] for _ in range(2)]
            rows = [identity, *rng.choices(moves, k=2)]
            cipher = encrypt(text, q, rows, sites)
            altered = [body.copy() for body in cipher]
            altered[1][2] = (altered[1][2] + 1) % n
            for ct in (cipher, altered):
                packet = dict(n=n, a=3, crib=text, ciphertext=ct, sites=sites, reset=q)
                anchors = extract(packet)
                fixed = units(packet, anchors, width)
                with Joint(packet, anchors, width) as model:
                    if fixed is not None:
                        domains = restrict_rows(anchors.arcs, fixed, n)
                        for w in anchors.windows:
                            path = prune(w, domains, n)
                            if path is None:
                                model.sat.add_clause([])
                                break
                            model.add_window(path)
                    for pair in product(moves, repeat=2):
                        pull = [identity, *pair]
                        fits = encrypt(text, q, pull, sites) == ct
                        if fits:
                            support_checks(packet, pull, anchors, width)
                            accepted += 1
                        blocked = not model.edges
                        pins = []
                        for x, row in model.edges.items():
                            for dest, src in enumerate(pull[x]):
                                edge = row[src].get(dest)
                                if edge is None:
                                    blocked = True
                                    break
                                pins.append(edge)
                        if not blocked:
                            blocked = not model.sat.solve(assumptions=pins)
                        assert fits == (not blocked)
                        checks += 1
                    assert model.sat.solve() == any(
                        encrypt(text, q, [identity, *pair], sites) == ct
                        for pair in product(moves, repeat=2))
                    decisions += 1
    return dict(complete_trajectory_decisions=decisions, key_tables=checks, accepted=accepted)


def run():
    return dict(status="PASS", touch_theorem=single_touch_checks(), toys=toy_checks(), known=known_checks())
