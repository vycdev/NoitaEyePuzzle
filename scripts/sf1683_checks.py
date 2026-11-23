"""Compare the W4 adapter and radius solver with literal practice keys."""

from itertools import permutations, product

import numpy as np

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from ef1662_checks import literal_walk
from fm1577_common import awake, encrypt, replay
from fm1577_encoding import opening_root
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues
from sf1683_prefix import prepare
from sf1683_proposal import layout, match_counts, project
from sm1645_prefix import key_projection


def packet_for(n, text, q, rows, *, names=None, moves=None):
    sites = [n*x//len(rows) for x in range(len(rows))]
    return dict(n=n, a=len(rows), sites=sites, names=names or [], moves=moves or [],
                crib=text, ciphertext=encrypt(text, q, rows, sites),
                lm='', source_model='')


def tuples(key):
    return tuple(key['q']), tuple(map(tuple, key['T']))


def literal_candidates(packet, stop):
    n, a = packet['n'], packet['a']
    decks = list(permutations(range(n)))
    options = [row for row in decks if sum(x != y for x, y in enumerate(row)) <= 4]
    fixed = {x: tuple(row) for x, row in packet['moves']}
    menu = [[fixed[x]] if x in fixed else options for x in range(a)]
    matching, tested = set(), 0
    for q in decks:
        if any(q[slot] != glyph for slot, glyph in packet['names']):
            continue
        if awake() >= stop:
            raise TimeoutError('Tiny literal key checks')
        for rows in product(*menu):
            tested += 1
            if literal_walk(packet, q, rows) is not None:
                matching.add((q, rows))
    return matching, tested


def check_solver(packet, seed, radius, stop):
    found = set()
    with CheckedCadical() as solver:
        pool, indicators, _ = prepare(solver, packet, seed, radius)
        values = ProjectedModel(FixedValues(solver))
        while awake() < stop:
            if not solver.solve():
                return found
            key = key_projection(pool, values)
            q, rows = tuples(key)
            assert (q, rows) not in found
            observed = [x in values for x in indicators]
            assert observed == [list(row) != center for row, center in zip(rows, seed['T'],
                                                                          strict=True)]
            assert replay(packet, key | dict(plaintext=packet['crib']), 'W4') == len(packet['crib'])
            found.add((q, rows))
            edges = [pool.names.forward[slot][glyph] for slot, glyph in enumerate(q)]
            edges += [move.inverse[slot][(old + 1) % pool.n]
                      for move, row in zip(pool.moves, rows, strict=True)
                      for slot, old in enumerate(row)]
            pool.formula.add(*(-lit for lit in edges if lit != TRUE))
    raise TimeoutError('Tiny SAT enumeration')


def check(stop):
    q = [2, 0, 3, 1]
    rows = [[1, 0, 2, 3], [1, 3, 0, 2]]
    text = [[0, 0, 1, 0, 1], [1, 1, 0, 1, 0]]
    normal = packet_for(4, text, q, rows)
    one_hot_q = np.eye(len(q))[q].T
    projected = project(np.eye(len(q))[rows], one_hot_q, normal)
    assert tuples(projected) == tuples(dict(q=q, T=rows))
    assert replay(normal, projected | dict(plaintext=text), 'W4') == 2
    assert match_counts(normal, projected) == list(map(len, text))

    q3, row3 = [0, 1, 2], [[0, 1, 2]]
    repeat = packet_for(3, [[0]*6], q3, row3)
    shuffle = repeat | dict(ciphertext=[[0, 1, 2, 0, 2, 1]])
    assert sorted(shuffle['ciphertext'][0]) == sorted(repeat['ciphertext'][0])
    assert opening_root(layout(shuffle), 'W4')['status'] == 'ROOT_COMPLETE'
    q5, row5 = [4, 2, 0, 1, 3], [[2, 1, 4, 3, 0], list(range(5))]
    pinned = packet_for(5, [[0, 1], [1, 0, 1]], q5, row5,
                        names=[[0, 4]], moves=[[0, row5[0]]])
    identity = [list(range(4)) for _ in rows]
    cases = [
        ('all_keys', packet_for(4, [[0], [1]], q, rows), [rows, identity]),
        ('round_trip', normal, [rows, identity]),
        ('fixed_move', pinned, [row5, [list(range(5)), row5[1]]]),
        ('same_histogram_impossible_shuffle', shuffle, [row3, [[1, 2, 0]]]),
    ]
    outcomes = {}
    for label, packet, centers in cases:
        expected, tested = literal_candidates(packet, stop)
        assert bool(expected) == (packet is not shuffle)
        counts = []
        for center in centers:
            result = []
            seed = dict(q=list(range(packet['n'])), T=center)
            for radius in (0, 1, 2, 6):
                near = {(deck, moves) for deck, moves in expected
                        if sum(list(row) != other for row, other in zip(moves, center, strict=True))
                        <= radius}
                sat = check_solver(packet, seed, radius, stop)
                assert sat == near, (label, radius, len(sat), len(near))
                result.append(len(sat))
            counts.append(result)
        outcomes[label] = dict(literal_keys_tested=tested, matching_keys=len(expected),
                               radii=[0, 1, 2, 6], projected_keys=counts)
    return dict(status='PASS', cases=outcomes, known_key_messages=2, known_key_letters=10,
                known_shapes=['transposition including row zero', 'four-cycle'],
                key_and_indicator_agreement=True)
