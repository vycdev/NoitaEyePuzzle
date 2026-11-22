"""Check short-move clauses against complete physical key sets and planted paths."""
import ctypes
from itertools import permutations
from pathlib import Path
import sys

from cf1617_toys import encode, fingerprint, packet
from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase, load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import assumptions, build, keys, opening_root, witness
from fm1577_worker import limit_reads
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from sc1629_paths import ClauseLimitExceeded, append, clauses
from sc1629_prefix import search
from wr1580_toys import brute


def as_case(source):
    return LayoutCase(**(source | {field: dict(source[field]) for field in ('names', 'moves')}))


def row_values(moves, rows):
    return [move.inverse[new].get((old + 1) % len(row), FALSE)
            for move, row in zip(moves, rows, strict=True) for new, old in enumerate(row)]


def projected(source, case, augmented, stop):
    found = set()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = build(solver, case, 'W4')
        metrics = append(pool) if augmented else None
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
            literals = assumptions(pool, key['q'], key['T'])
            assert FALSE not in literals
            pool.formula.add(*(-lit for lit in literals))
    return found, metrics


def trace_sites(row, start, count):
    # Rotate and deal flags, just like physical cards, without SAT arc indexing.
    flags = tuple(slot == start for slot in range(len(row)))
    path = [start]
    for _ in range(count):
        rotated = flags[1:] + flags[:1]
        flags = tuple(rotated[i] for i in row)
        path.append(flags.index(True))
    return path


def row_only_probe(source, good, bad, equal, steps):
    case = as_case(source)
    good_path = trace_sites(good[0], case.readers[0], steps)
    bad_path = trace_sites(bad[0], case.readers[0], steps)
    assert (good_path[-1] == case.readers[1]) == equal
    assert (bad_path[-1] == case.readers[1]) != equal
    assert not equal or good_path[1] != bad_path[1]
    root = opening_root(case, 'W4')
    assert root['status'] == 'ROOT_COMPLETE'
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        _, moves = keys(formula, case, root['root_domains'], 'W4')
        extra, metrics = clauses(case, moves)
        good_values, bad_values = (row_values(moves, rows) for rows in (good, bad))
        assert FALSE not in good_values and FALSE not in bad_values
        assert solver.solve(assumptions=good_values) and solver.solve(assumptions=bad_values)
        for clause in extra:
            formula.add(*clause)
        assert solver.solve(assumptions=good_values) and not solver.solve(assumptions=bad_values)
    return dict(genuine_slots=good_path, rejected_slots=bad_path, endpoint_reader=case.readers[1],
                equal_glyphs=equal, good_rows=good, rejected_rows=bad,
                stock_row_only_accepts=True, augmented_row_only_accepts=False, **metrics)


def exhaustive(stop):
    identity = list(range(5))
    switch = [2, 1, 0, 3, 4]
    sites, q = [3, 1], identity
    text = [[0, 0, 1]]
    pure, moved = [identity, identity], [switch, identity]
    same, different = (packet(q, rows, sites, text) for rows in (pure, moved))
    same_three = packet(q, pure, [3, 0], [[0, 0, 0, 1]])
    probes = {
        'equal_wrong_intermediate': row_only_probe(same, pure, moved, True, 2),
        'different_forbidden_return': row_only_probe(different, moved, pure, False, 2),
        'equal_three_repeated_updates': row_only_probe(same_three, pure, [[0, 2, 1, 3, 4], identity], True, 3),
    }
    fixtures = [('equal-gap-2', same, pure), ('different-gap-2', different, moved),
                ('equal-gap-3', same_three, pure)]
    for n in (4, 5, 6):
        q = list(range(2, n)) + [0, 1]
        cycle = [1, 2, 3, 0, *range(4, n)]
        rows = [cycle, list(range(n))]
        text = [[0, 1, 0, 0, 1, 1, 0, 1], [0, 1, 1, 0, 1], [1, 0, 1, 1, 0, 0]]
        source = packet(q, rows, [n - 1, 0], text)
        fixtures.append((f'{n}-four-cycle', source, rows))
        fixtures.append((f'{n}-fixed-four-cycle', source | dict(names=[[1, q[1]]], moves=[[0, cycle]]), rows))
    bad = packet([2, 0, 1, 3], [[1, 2, 3, 0], [0, 1, 2, 3]], [3, 1], [[0, 1], [0]])
    bad['ciphertext'][1][0] = (bad['ciphertext'][1][0] + 1) % 4
    fixtures.append(('reset-contradiction', bad, None))

    details = {}
    for label, source, rows in fixtures:
        assert awake() < stop
        case = as_case(source)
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
        augmented, metrics = projected(source, case, True, stop)
        assert stock == augmented == expected, (label, len(stock), len(augmented), len(expected))
        if not case.names and not case.moves:
            for arm in ('stock', 'augmented'):
                result = search(source, case, arm, None, lambda _: None)
                assert result['status'] == ('SAT' if expected else 'UNSAT')
                if expected:
                    assert fingerprint(result['certificate']) in expected
        details[label] = dict(cards=n, legal_rows=len(universe), row_tuples=len(universe)**case.a,
                              projected_keys=len(expected), shortmoves=metrics)
    return dict(projected_sets=details, row_only_probes=probes)


def known(prefix_path, answer_path):
    source, answer = read(prefix_path), read(answer_path)
    case = load_case(prefix_path)
    key = {field: answer[field] for field in ('q', 'T')} | dict(plaintext=source['crib'])
    assert answer['readers'] == source['sites']
    assert [body[:len(crib)] for body, crib in zip(answer['plaintext'], case.crib, strict=True)] == case.crib
    assert replay(source, key, 'W4') == len(case.crib)
    assert encode(key['q'], key['T'], case.readers, case.crib) == case.ciphertext
    root = opening_root(case, 'W4')
    assert root['status'] == 'ROOT_COMPLETE'
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        _, moves = keys(formula, case, root['root_domains'], 'W4')
        try:
            extra, metrics = clauses(case, moves)
        except ClauseLimitExceeded as error:
            return dict(status='CLAUSE_LIMIT', detail=str(error))
        selected = set(row_values(moves, key['T'])) | {TRUE}
        assert FALSE not in selected
        assert all(any((lit in selected if lit > 0 else -lit not in selected) for lit in row) for row in extra)
    return dict(status='PASS', exact_messages=len(case.crib), known_letters=sum(map(len, case.crib)), **metrics)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, mode, *args = sys.argv[1:]
    output, paths = Path(out), list(map(Path, args))
    limit_reads([output, output.with_suffix('.json.tmp'), *paths])
    if mode == 'tiny':
        result = dict(status='PASS', **exhaustive(float(stop)))
    else:
        assert mode == 'known'
        rows = {prefix.name.removesuffix('.prefix.json'): known(prefix, answer)
                for prefix, answer in zip(paths[::2], paths[1::2], strict=True)}
        result = dict(status='PASS' if all(row['status'] == 'PASS' for row in rows.values()) else 'CLAUSE_LIMIT',
                      cases=rows)
    write(output, result)
