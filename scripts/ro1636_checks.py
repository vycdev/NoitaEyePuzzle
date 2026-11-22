"""Check return direction and exact projected puzzle keys against physical decks."""
import ctypes
from itertools import combinations, permutations
from pathlib import Path
import sys

from cf1617_toys import encode, fingerprint, packet
from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase, load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import MovePool, assumptions, build, opening_root, witness
from lg1603_worker import restrict
from pysat.solvers import Cadical300
from ro1636_returns import append, markers
from sc1409_replay_sat import FALSE, TRUE, Permutation
from sc1409_sat import CountOnly, FixedValues, SEED
from wr1580_toys import brute


def projected(source, case, returns, stop):
    found = set()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = build(solver, case, 'W4')
        metrics = append(pool, enforce_fraction=False) if returns else None
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            assert awake() < stop
            key, _ = witness(pool, values)
            assert replay(source, key, 'W4') == len(case.crib)
            assert encode(key['q'], key['T'], case.readers, key['plaintext']) == case.ciphertext
            signature = fingerprint(key)
            assert signature not in found
            found.add(signature)
            pool.formula.add(*(-lit for lit in assumptions(pool, key['q'], key['T'])))
    return found, metrics


def physical_path(rows, word, anchor):
    deck = tuple(range(len(rows[0])))
    path = [anchor]
    for letter in word:
        rotated = deck[1:] + deck[:1]
        deck = tuple(rotated[old] for old in rows[letter])
        path.append(deck.index(anchor))
    return path


def row_probe():
    n = 6
    rows = [[1, 2, 3, 0, 4, 5], list(range(n))]
    word = [0, 1, 0, 1, 0]
    alternate_order = [1, 0, 0, 1, 0]
    start = next(site for site in range(n)
                 if physical_path(rows, word, site)[-1] != physical_path(rows, alternate_order, site)[-1])
    correct = physical_path(rows, word, start)
    wrong = physical_path(rows, alternate_order, start)[-1]
    assert any(physical_path(rows, [0, 1], site)[-1] != physical_path(rows, [1, 0], site)[-1]
               for site in range(n))
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        moves = [Permutation(formula, [(1 << n) - 1] * n) for _ in rows]
        fixed = [move.inverse[new][(old + 1) % n]
                 for move, row in zip(moves, rows, strict=True) for new, old in enumerate(row)]
        assert solver.solve(assumptions=fixed)
        # This entire probe has row matrices and marker bits, with no reset
        # name or glyph slots. Try the wrong endpoint after the valid one.
        layers = markers(formula, moves, word, start, correct[-1], formula.raw)
        assert solver.solve(assumptions=fixed)
        checked = 0
        for index, layer in enumerate(layers):
            for site, marker in enumerate(layer):
                opposing = -marker if site == correct[index] else marker
                assert opposing == FALSE or not solver.solve(assumptions=[*fixed, opposing])
                checked += 1
        markers(formula, moves, word, start, wrong, formula.raw)
        assert not solver.solve(assumptions=fixed)
    return dict(cards=n, rows=rows, word=word, reordered_word=alternate_order, physical_slots=correct,
                slot_polarities_checked=checked, wrong_end=wrong,
                fixed_rows_sat_before_marker=True, right_end_sat=True, wrong_end_unsat=True,
                reset_or_glyph_variables=0)


def exhaustive(stop):
    fixtures = []
    for n in (4, 5, 6):
        q = list(range(2, n)) + [0, 1]
        identity = list(range(n))
        cycle = [1, 2, 3, 0, *range(4, n)]
        text = [[0, 1] * 6 + [0], [0, 1] * 5 + [1, 0, 1], [1] + [0, 1] * 6,
                [0] * 8 + [1, 0, 1, 0, 1]]
        for label, rows in [('advance', [identity, identity]), ('cycle', [cycle, identity])]:
            source = packet(q, rows, [n - 1, n - 2], text)
            fixtures.append((f'{n}-{label}', source, rows))
            if label == 'cycle':
                fixtures.append((f'{n}-fixed-cycle', source | dict(names=[[1, q[1]]], moves=[[0, cycle]]), rows))
    bad = packet([2, 0, 1, 3], [[1, 2, 3, 0], [0, 1, 2, 3]], [3, 1],
                 [[0, 1] * 3, [0, 1] * 3])
    bad['ciphertext'][1][0] = (bad['ciphertext'][1][0] + 1) % 4
    fixtures.append(('reset-contradiction', bad, None))
    details = {}
    for label, source, rows in fixtures:
        assert awake() < stop
        case = LayoutCase(**(source | {field: dict(source[field]) for field in ('names', 'moves')}))
        n = case.n
        universe = [(row, tuple((old + 1) % n for old in row)) for row in permutations(range(n))
                    if sum(i != old for i, old in enumerate(row)) <= 4]
        expected, = brute(n, [case.readers], case.crib, case.ciphertext, universe)
        expected = {(q, moves) for q, moves in expected if all(q[i] == x for i, x in case.names.items())
                    and all(moves[i] == tuple(row) for i, row in case.moves.items())}
        if rows is not None:
            assert any(found == tuple(map(tuple, rows)) for _, found in expected)
        else:
            assert not expected
        stock, _ = projected(source, case, False, stop)
        returns, metrics = projected(source, case, True, stop)
        assert stock == returns == expected, (label, len(stock), len(returns), len(expected))

        by_body = [[] for _ in case.crib]
        for rel in metrics['selection']:
            for body, start in rel['observations']:
                by_body[body].append((start, start + len(rel['word'])))
        overlaps = sum(max(s, t) < min(e, f)
                       for observations in by_body for (s, e), (t, f) in combinations(observations, 2))
        details[label] = dict(cards=n, row_tuples=len(universe)**case.a, keys=len(expected),
                              selected=metrics['selected_relations'], added_clauses=metrics['added']['clauses'],
                              selected_repeated_letters=metrics.get('selected_repeated_letters', 0),
                              overlaps=overlaps, shared_occurrences_removed=
                              sum(metrics.get('raw_by_gap', {}).values()) - metrics.get('shared_prefix_deduplicated', 0))
    assert any(case['overlaps'] for case in details.values())
    assert any(case['selected_repeated_letters'] for case in details.values())
    assert any(case['shared_occurrences_removed'] for case in details.values())
    assert any(case['selected'] and 'cycle' in label for label, case in details.items())
    return dict(projected_sets=details, row_probe=row_probe())


def plan(prefix_path):
    case = load_case(prefix_path)
    pool = MovePool(MeteredFormula(CountOnly()), case, opening_root(case, 'W4'), 'W4')
    assert pool.names is not None and not case.names and not case.moves
    return append(pool)


def known(prefix_path, full_path, answer_path):
    crop, full, answer = map(read, (prefix_path, full_path, answer_path))
    case = load_case(prefix_path)
    assert answer['readers'] == crop['sites'] == full['sites']
    key = {field: answer[field] for field in ('q', 'T', 'plaintext')}
    assert encode(key['q'], key['T'], case.readers, key['plaintext']) == full['ciphertext']
    assert replay(full, key, 'W4') == len(case.crib)
    assert [body[:len(crib)] for body, crib in zip(key['plaintext'], case.crib, strict=True)] == case.crib
    assert encode(key['q'], key['T'], case.readers, case.crib) == case.ciphertext
    assert replay(crop, key | dict(plaintext=case.crib), 'W4') == len(case.crib)
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = build(solver, case, 'W4')
        metrics = append(pool)
        for rel in metrics['selection']:
            assert physical_path(key['T'], rel['word'], rel['start'])[-1] == rel['end']
        fixed = assumptions(pool, key['q'], key['T'])
        assert FALSE not in fixed and solver.solve(assumptions=fixed)
        got, _ = witness(pool, ProjectedModel(FixedValues(solver)))
        assert fingerprint(got) == fingerprint(key) and got['plaintext'] == case.crib
        decisions = solver.accum_stats()['decisions']
    return dict(exact_prefix_messages=len(case.crib), exact_full_messages=len(case.crib),
                known_letters=sum(map(len, case.crib)), sat_decisions=decisions, **metrics)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, mode, *args = sys.argv[1:]
    output, paths = Path(out), list(map(Path, args))
    restrict([output, output.with_suffix('.json.tmp'), *paths])
    result = dict(status='PASS')
    if mode == 'tiny':
        result.update(exhaustive(float(stop)))
    elif mode == 'plan':
        result['cases'] = {path.name.removesuffix('.prefix.json'): plan(path) for path in paths}
    else:
        assert mode == 'known'
        triples = zip(paths[::3], paths[1::3], paths[2::3], strict=True)
        result['cases'] = {prefix.name.removesuffix('.prefix.json'): known(prefix, full, answer)
                           for prefix, full, answer in triples}
    write(output, result)
