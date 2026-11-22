"""Compare exhaustive physical key sets and check supplied-key round trips."""
import ctypes
from itertools import permutations
from pathlib import Path
import sys

from cf1617_toys import encode, fingerprint, packet
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase, load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import assumptions, opening_root
from fm1577_worker import limit_reads
from rc1625_prefix import build, in_original, search
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues, SEED
import wl1585_coordinates as r1
from wr1580_toys import brute


def as_case(source):
    return LayoutCase(**(source | {field: dict(source[field]) for field in ('names', 'moves')}))


def selected(pool, key, mapping):
    return (assumptions(pool, key['q'], key['T']) if mapping is None
            else r1.assumptions(pool, key, mapping))


def keys(source, case, arm, stop):
    found = set()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool, mapping = build(solver, case, arm)
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            assert awake() < stop
            key = in_original(pool, values, mapping)
            assert replay(source, key, 'W4') == len(case.crib)
            signature = fingerprint(key)
            assert signature not in found
            found.add(signature)
            literals = selected(pool, key, mapping)
            assert FALSE not in literals
            pool.formula.add(*(-lit for lit in literals))
    return found


def exhaustive(stop):
    fixtures = []
    for n in (4, 5, 6):
        q = list(range(2, n)) + [0, 1]
        cycle = [1, 2, 3, 0, *range(4, n)]
        rows = [cycle, list(range(n))]
        text = [[0, 1, 0, 0, 1, 1, 0, 1], [0, 1, 1, 0, 1], [1, 0, 1, 1, 0, 0]]
        for sites in ([n-1, 0], [1, n-2]):
            source = packet(q, rows, sites, text)
            fixtures.append((f'{n}-{sites[0]}-unknown', source, (tuple(q), tuple(map(tuple, rows)))))
            fixtures.append((f'{n}-{sites[0]}-fixed', source | dict(names=[[1, q[1]]], moves=[[0, cycle]]),
                             (tuple(q), tuple(map(tuple, rows)))))
    fixtures.append(('interior-impossible', dict(n=5, a=1, sites=[3], crib=[[0, 0, 0, 0]],
                    ciphertext=[[0, 1, 0, 2]], names=[], moves=[], lm='-', source_model='-'), None))
    bad = packet([2, 0, 1, 3], [[1, 2, 3, 0], [0, 1, 2, 3]], [3, 1], [[0, 1], [0]])
    bad['ciphertext'][1][0] = (bad['ciphertext'][1][0]+1) % 4
    fixtures.append(('reset-impossible', bad, None))

    details = {}
    for label, source, planted in fixtures:
        case = as_case(source)
        n = case.n
        universe = [row for row in permutations(range(n)) if sum(i != old for i, old in enumerate(row)) <= 4]
        if case.a == 2:
            expected, = brute(n, [case.readers], case.crib, case.ciphertext,
                              [(row, tuple((old+1) % n for old in row)) for row in universe])
        else:
            expected = {(q, (row,)) for q in permutations(range(n)) for row in universe
                        if encode(q, [row], case.readers, case.crib) == case.ciphertext}
        expected = {(q, rows) for q, rows in expected if all(q[i] == x for i, x in case.names.items())
                    and all(rows[i] == tuple(row) for i, row in case.moves.items())}
        assert (planted in expected) if planted is not None else not expected
        stock, moved = (keys(source, case, arm, stop) for arm in ('stock', 'r1'))
        assert stock == moved == expected, (label, len(stock), len(moved), len(expected))
        _, advance, _ = r1.relabel(case)
        root_status = opening_root(case, 'W4')['status']
        if label == 'interior-impossible':
            assert root_status == 'ROOT_COMPLETE'
        details[label] = dict(cards=n, row_tuples=len(universe)**case.a, projected_keys=len(expected),
                              nontrivial_advance=advance != list(range(1, n))+[0],
                              planted_four_cycle_present=planted in expected, opening_status=root_status)
        if not case.names and not case.moves:
            # Exercise the real benchmark wrapper, including its original-coordinate replay.
            for arm in ('stock', 'r1'):
                result = search(source, case, arm, None, lambda _: None)
                assert result['status'] == ('SAT' if expected else 'UNSAT')
                if expected:
                    assert fingerprint(result['certificate']) in expected
    assert any(row['nontrivial_advance'] and row['planted_four_cycle_present'] for row in details.values())
    return details


def known_key(prefix_path, answer_path, stop):
    source, answer = read(prefix_path), read(answer_path)
    case = load_case(prefix_path)
    key = {field: answer[field] for field in ('q', 'T')}
    key['plaintext'] = source['crib']
    moved, advance, mapping = r1.relabel(case)
    assert mapping != list(range(case.n)) and advance != list(range(1, case.n))+[0]
    q = r1.reposition(key['q'], mapping)
    rows = [r1.conjugate(row, mapping) for row in key['T']]
    assert r1.in_original(dict(q=q, T=rows, plaintext=key['plaintext']), mapping) == key
    for body, cipher in zip(case.crib, case.ciphertext, strict=True):
        deck = q
        for letter, glyph in zip(body, cipher, strict=True):
            assert deck[moved.readers[letter]] == glyph
            deck = [deck[advance[old]] for old in rows[letter]]

    counts = {}
    for arm in ('stock', 'r1'):
        assert awake() < stop
        began = awake()
        with CheckedCadical() as solver:
            solver.configure({'seed': SEED})
            pool, mapping = build(solver, case, arm)
            literals = selected(pool, key, mapping)
            assert FALSE not in literals and solver.solve(assumptions=literals)
            values = ProjectedModel(FixedValues(solver))
            recovered = in_original(pool, values, mapping)
            assert recovered == key
            assert replay(source, recovered, 'W4') == len(case.crib)
            assert encode(recovered['q'], recovered['T'], case.readers, recovered['plaintext']) == case.ciphertext
            counts[arm] = dict(cnf=pool.formula.counts(), sat=solver.accum_stats(),
                               awake_seconds=round(awake()-began, 3))
    return dict(messages=len(case.crib), letters=sum(map(len, case.crib)), arms=counts,
                coordinate_map=r1.floor_map(case), advance=advance)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, mode, *inputs = sys.argv[1:]
    output, stop = Path(out), float(stop)
    paths = list(map(Path, inputs))
    limit_reads([output, output.with_suffix('.json.tmp'), *paths])
    if mode == 'toys':
        data = exhaustive(stop)
    else:
        assert mode == 'known'
        data = {prefix.stem: known_key(prefix, answer, stop)
                for prefix, answer in zip(paths[::2], paths[1::2], strict=True)}
    write(output, dict(status='PASS', mode=mode, checks=data))
