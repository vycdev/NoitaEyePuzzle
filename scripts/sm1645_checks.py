"""Finite projected-key checks for whole-message refinement."""
from itertools import permutations, product
from pathlib import Path
import sys

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, replay, write
from fm1577_encoding import assumptions, build
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_prefix import PrefixPool, crop_agreement, key_projection, longest, search, subset


def literal(text, q, rows, readers):
    cards = list(q)
    result = []
    for letter in text:
        result.append(cards[readers[letter]])
        rotated = cards[1:] + cards[:1]
        cards = [rotated[old] for old in rows[letter]]
    return result


def packet(q, rows, text):
    n, a = len(q), len(rows)
    readers = [n*x//a for x in range(a)]
    return dict(n=n, a=a, sites=readers, names=[], moves=[], crib=text,
                ciphertext=[literal(body, q, rows, readers) for body in text], lm='-', source_model='-')


def fingerprint(key):
    return tuple(key['q']), tuple(map(tuple, key['T']))


def finite(case):
    universe = list(permutations(range(case.n)))
    moves = [p for p in universe if sum(i != old for i, old in enumerate(p)) <= 4]
    hits = set()
    for key in product(universe, *([moves] * case.a)):
        q, *rows = key
        if all(literal(text, q, rows, case.readers) == cipher
               for text, cipher in zip(case.crib, case.ciphertext, strict=True)):
            hits.add((q, tuple(rows)))
    return hits, len(universe) * len(moves)**case.a


def enumerate_sat(p, staged):
    case = LayoutCase(**(p | dict(names={}, moves={})))
    seen, activations = set(), []
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        if staged:
            menu = PrefixPool(solver, case, longest(case))
            pool = menu.pool
        else:
            pool = build(solver, case, 'W4')
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            key = key_projection(pool, values)
            mismatches = crop_agreement(p, key)
            rejected = next((i for i, t in enumerate(mismatches) if t is not None), None)
            if rejected is not None:
                assert staged and rejected not in menu.active
                pins = assumptions(pool, key['q'], key['T'])
                menu.activate(rejected)
                assert not solver.solve(assumptions=pins), 'Rejected key survived adding its failed crop'
                activations.append(rejected+1)
                continue
            k = fingerprint(key)
            assert k not in seen
            seen.add(k)
            pool.formula.add(*(-lit for lit in assumptions(pool, key['q'], key['T']) if lit != TRUE))
    return seen, activations


def run(stop, trace):
    q, rows = [1, 0, 3, 2], [[0, 1, 2, 3], [1, 2, 3, 0]]
    p = packet(q, rows, [[0]*7, [0]*9, [0]*8, [0, 1, 1, 0, 1, 0]])
    contradiction = packet(q, rows, [[0]*7, [0]*9, [0]*8, [0]*3])
    contradiction['ciphertext'][3][-1] = (contradiction['ciphertext'][3][-1]+1) % 4
    p5 = packet([4, 1, 0, 3, 2], [[1, 2, 3, 0, 4]], [[0]*8, [0]*6, [0]*6, [0]*4])
    p3 = packet([1, 2, 0], [[1, 2, 0], [0, 2, 1]], [[0, 1], [1, 0], [0, 0], [1]])
    results = []
    for name, query in [('shared_four_cycle', p), ('incompatible_activated_crop', contradiction),
                        ('five_cards_row_width_bound', p5), ('three_cards_tied_lengths', p3)]:
        assert awake() < stop
        case = LayoutCase(**(query | dict(names={}, moves={})))
        truth, checked = finite(case)
        eager, _ = enumerate_sat(query, False)
        staged, moves = enumerate_sat(query, True)
        assert eager == truth == staged, (name, len(eager), len(truth), len(staged))
        results.append(dict(case=name, legal_keys_enumerated=checked, full_projected_keys=len(truth),
                            initial=[i+1 for i in longest(case)], activations=moves))
    assert results[0]['activations'] == [4]
    assert results[1]['activations'] == [4] and results[1]['full_projected_keys'] == 0
    assert results[-1]['initial'] == [1, 2, 3]

    case = LayoutCase(**(p | dict(names={}, moves={})))
    wrong = dict(q=q, T=[rows[0], list(range(4))])
    good = dict(q=q, T=rows, plaintext=p['crib'], sites=p['sites'])
    with CheckedCadical() as solver:
        menu = PrefixPool(solver, case, longest(case))
        pool = menu.pool
        forced_wrong = assumptions(pool, wrong['q'], wrong['T'])
        assert solver.solve(assumptions=forced_wrong)
        assert crop_agreement(p, wrong) == [None, None, None, 2]
        menu.activate(3)
        assert not solver.solve(assumptions=forced_wrong)
        assert solver.solve(assumptions=assumptions(pool, q, rows))
        assert key_projection(pool, ProjectedModel(FixedValues(solver))) == dict(q=q, T=rows)
    assert replay(p, good, 'W4') == 4
    incompatible = search(contradiction, 'staged', stop, lambda _: None, trace)
    assert incompatible['status'] == 'UNSAT_CHECKED' and incompatible['active'] == [2, 3, 1, 4]
    compatible = search(p, 'staged', stop, lambda _: None, trace)
    assert compatible['status'] == 'SAT' and compatible['activations'][0]['body'] == 4
    available, checked = finite(subset(case, longest(case)))
    assert fingerprint(wrong) in available and fingerprint(good) in available
    return dict(status='PASS', projected_set_cases=results, original_subset_keys=len(available),
                original_subset_legal_enumerated=checked, planted_replay_messages=4,
                rejected_wrong_key=dict(first_failed_body=4, first_failed_letter=3, shares_opening=True),
                actual_refinement_solves=compatible['solves'], checked_incompatible=incompatible['refutation'])


if __name__ == '__main__':
    out, deadline, proof = sys.argv[1:]
    write(out, run(float(deadline), Path(proof)))
