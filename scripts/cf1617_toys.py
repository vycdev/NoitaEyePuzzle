"""Exhaustive small independent W4 deck oracles and a refinement witness."""
import ctypes
from itertools import permutations, product
from pathlib import Path
import sys

from cf1617_trajectories import INITIAL_GLYPHS, Position, PrefixTree, enumerate_keys, link, mismatches
from cg1426_pool import MeteredFormula
from fm1577_common import write
from lg1603_worker import restrict
from pysat.solvers import Cadical300
from sc1409_replay_sat import Permutation, members


def encode(q, rows, sites, text):
    """Rotate first, then apply each row to the rotated deck."""
    cipher = []
    for body in text:
        deck, out = tuple(q), []
        for letter in body:
            out.append(deck[sites[letter]])
            rotated = deck[1:] + deck[:1]
            deck = tuple(rotated[old] for old in rows[letter])
        cipher.append(out)
    return cipher


def packet(q, rows, sites, crib):
    return dict(n=len(q), a=len(rows), sites=sites, crib=crib, names=[], moves=[],
                lm='-', source_model='-', ciphertext=encode(q, rows, sites, crib))


def fingerprint(key):
    return tuple(key['q']), tuple(map(tuple, key['T']))


def oracle(case):
    resets = list(permutations(range(case['n'])))
    moves = [row for row in resets if sum(i != x for i, x in enumerate(row)) <= 4]
    matches = set()
    for rows in product(moves, repeat=case['a']):
        for reset in resets:
            if encode(reset, rows, case['sites'], case['crib']) == case['ciphertext']:
                matches.add((reset, rows))
    return len(resets) * len(moves) ** case['a'], matches


def key_set(case, count):
    emitted = [fingerprint(k) for k in enumerate_keys(case, start_count=count, exhaust=True)]
    assert len(set(emitted)) == len(emitted), 'duplicate complete key'
    return set(emitted)


def probe_wide_transport():
    """Decide every ordered pair of positions with the same 29-card row fixed."""
    n = 29
    masks = [(1 << n) - 1] * n
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        row = list(range(n))
        row[:4] = [3, 0, 1, 2]
        pull = [(old + 1) % n for old in row]
        move = Permutation(formula, masks)
        fixed = [move.inverse[new][old] for new, old in enumerate(pull)]
        left, right = (Position({i: formula.fresh() for i in members(masks[0])}) for _ in range(2))
        for position in (left, right):
            formula.exactly_one(list(position.choices.values()))
        from collections import Counter
        metrics = Counter()
        link(formula, left, right, move, 5, metrics)
        assert metrics == {'binary_edges': 1}
        for old, new in product(range(n), repeat=2):
            linked = solver.solve(assumptions=[*fixed, left.choices[old], right.choices[new]])
            assert linked == (pull[new] == old)
    return dict(site_pairs=n**2, accepted=n, clauses=formula.clauses)


def run(output):
    q4, q5 = [2, 0, 3, 1], [0, 2, 4, 1, 3]
    cycle4, identity4 = [1, 2, 3, 0], list(range(4))
    identity5 = list(range(5))
    shared = packet(q4, [cycle4, identity4], [0, 2], [[0, 0, 1, 0], [0, 1, 1], [1, 0, 0, 1]])
    assert shared['crib'][0][0] == shared['crib'][1][0]
    assert len(PrefixTree(shared).parents) < sum(map(len, shared['crib']))
    multiple = packet(q4, [cycle4, identity4], [0, 2], [[0], [1]])
    root_bad = packet(q4, [cycle4], [0], [[0, 0], [0]])
    root_bad['ciphertext'][1][0] = (root_bad['ciphertext'][1][0] + 1) % 4
    interior_bad = packet(q4, [identity4], [0], [[0, 0, 0, 0]])
    interior_bad['ciphertext'] = [[0, 1, 0, 2]]
    refinement = packet(q5, [identity5], [0], [[0, 0, 0, 0], [0, 0]])
    planted = dict(q=q5, T=[identity5], plaintext=refinement['crib'])
    assert PrefixTree(refinement).rank[0] == q5[0]  # root-only initial trajectory
    evidence = []

    def prove(pool, rejected, added):
        solver = pool.formula.solver
        assert solver.solve(assumptions=pool.key_literals(planted)) is True
        assert any(row['expected'] == added for row in mismatches(refinement, rejected))
        evidence.append(dict(added=added, rejected_key=rejected, after='UNSAT', planted_after='SAT'))

    stream = enumerate_keys(refinement, start_count=1, on_refinement=prove)
    try:
        recovered = next(stream)
    finally:
        stream.close()
    assert evidence and not mismatches(refinement, recovered)
    rows = []
    for name, case in [('shared-four-cycle', shared), ('multiple', multiple), ('root-conflict', root_bad),
                       ('trajectory-conflict', interior_bad), ('refinement-plant', refinement)]:
        checked, expected = oracle(case)
        all_tracked = key_set(case, case['n'])
        refined = key_set(case, 1)
        production = key_set(case, INITIAL_GLYPHS)
        assert all_tracked == refined == production == expected, name
        if name == 'shared-four-cycle':
            assert (tuple(q4), (tuple(cycle4), tuple(identity4))) in expected
        elif name == 'multiple':
            assert len(expected) > 1
        elif name.endswith('conflict'):
            assert not expected
        rows.append(dict(case=name, enumerated=checked, oracle_keys=len(expected), all_tracked=len(all_tracked),
                         refined=len(refined), production_initial_rule=len(production)))
    write(output, dict(status='PASS', rows=rows, wide_transport=probe_wide_transport(),
                       toy_initial_glyph=q5[0], toy_packet=refinement, planted=planted,
                       refinement_evidence=evidence, recovered=recovered))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, _deadline = sys.argv[1:]
    output = Path(out)
    restrict([output, output.with_suffix('.json.tmp')])
    run(output)
