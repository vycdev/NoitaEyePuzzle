"""Check independent move cuts and failed cores against literal W4 replay."""

from itertools import permutations, product
from random import Random

from cg1426_pool import ProjectedModel
from cg1689_sat import LEVELS, active_gates, next_cutoffs, prepare, search
from ef1662_checks import literal_walk, shuffles
from fm1577_common import awake, replay
from fm1577_encoding import assumptions
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues
from sf1683_checks import packet_for
from tr1687_sat import witness


def legal_keys(packet, menu, stop):
    names = {slot: glyph for slot, glyph in packet['names']}
    fixed = {x: tuple(row) for x, row in packet['moves']}
    resets = [q for q in permutations(range(packet['n']))
              if all(q[i] == glyph for i, glyph in names.items())]
    menus = [[fixed[x]] if x in fixed else menu for x in range(packet['a'])]
    tested, found = 0, {}
    for q in resets:
        if awake() >= stop:
            raise TimeoutError('Tiny literal enumeration')
        for rows in product(*menus):
            tested += 1
            text = literal_walk(packet, q, rows)
            if text is not None:
                found[q, rows] = text
    return found, tested


def restrict_keys(keys, rankings, cutoffs):
    limits = [None if m is None else set(map(tuple, rows[:m]))
              for rows, m in zip(rankings, cutoffs, strict=True)]
    return {key: text for key, text in keys.items()
            if all(limit is None or row in limit for row, limit in
                   zip(key[1], limits, strict=True))}


def enumerate_sat(packet, rankings, cutoffs, stop):
    found = {}
    with Cadical300() as solver:
        pool, gates, _ = prepare(solver, packet, rankings)
        if pool.names is None:
            assert not solver.solve()
            return found
        active = list(active_gates(gates, cutoffs))
        values = ProjectedModel(FixedValues(solver))
        while awake() < stop:
            if not solver.solve(assumptions=active):
                return found
            key = witness(pool, values, packet)
            index = tuple(key['q']), tuple(map(tuple, key['T']))
            assert index not in found
            found[index] = tuple(map(tuple, key['plaintext']))
            pins = assumptions(pool, key['q'], key['T'])
            assert FALSE not in pins
            pool.formula.add(*(-lit for lit in pins if lit != TRUE))
    raise TimeoutError('Tiny SAT enumeration')


def check(stop):
    q = [2, 0, 3, 1]
    rows = [[1, 0, 2, 3], [1, 3, 0, 2]]
    text = [[0, 0, 1, 0, 1], [1, 1, 0, 1, 0]]
    q5 = [4, 2, 0, 1, 3]
    rows5 = [[2, 1, 4, 3, 0], list(range(5))]
    hidden = packet_for(5, [[0, 1, 1], [1, 0, 1]], q5, rows5,
                        names=[[0, 4]], moves=[[0, rows5[0]]])
    hidden['crib'][0][-1] = None
    pinned = packet_for(4, text, q, rows, names=[[0, q[0]]], moves=[[0, rows[0]]])
    cases = [('unused_rows', packet_for(4, [[0], [1]], q, rows)),
             ('pinned_roundtrip', pinned), ('pinned_hidden_tail', hidden)]
    cases.extend((label, packet) for label, packet, _ in shuffles())

    rng = Random(1689001)
    details = {}
    for name, packet in cases:
        a = packet['a']
        menu = [move for move in permutations(range(packet['n']))
                if sum(i != j for i, j in enumerate(move)) <= 4]
        rankings = [[list(row) for row in rng.sample(menu, len(menu))] for _ in range(a)]
        literal, count = legal_keys(packet, menu, stop)
        if literal:
            _, moves = next(iter(literal))
            for x, move in enumerate(moves):
                rankings[x].remove(list(move))
                rankings[x].insert(x % 3, list(move))
        vectors = [[None] * a, [2] * a, [8] * a, [32] * a, [128] * a,
                   [None if x % 2 == 0 else 2 for x in range(a)],
                   [2 if x % 2 == 0 else None for x in range(a)]]
        compared = []
        for m in vectors:
            expected = restrict_keys(literal, rankings, m)
            actual = enumerate_sat(packet, rankings, m, stop)
            assert actual == expected, (name, m, len(actual), len(expected))
            compared.append(dict(m=m, keys=len(actual)))

        # A second incremental instance tests the conflict before any key is blocked.
        with Cadical300() as solver:
            pool, gates, _ = prepare(solver, packet, rankings)
            m = [2] * a
            core_steps = []
            if pool.names is not None:
                values = ProjectedModel(FixedValues(solver))
                while awake() < stop:
                    active = active_gates(gates, m)
                    expected = restrict_keys(literal, rankings, m)
                    sat = solver.solve(assumptions=list(active))
                    assert sat == bool(expected)
                    if sat:
                        witness(pool, values, packet)
                        break
                    core = solver.get_core() or []
                    core_rows = sorted(active[lit] for lit in core)
                    assert not solver.solve(assumptions=core)
                    core_vector = [cut if x in core_rows else None for x, cut in enumerate(m)]
                    assert not restrict_keys(literal, rankings, core_vector)
                    complement = [cut if x not in core_rows else None for x, cut in enumerate(m)]
                    residual_sat = solver.solve(assumptions=list(active_gates(gates, complement)))
                    assert residual_sat == bool(restrict_keys(literal, rankings, complement))
                    widened = next_cutoffs(m, core_rows)
                    core_steps.append(dict(m=m, core=core_rows, m_after=widened,
                                           dropping_core_allows_key=residual_sat))
                    if not core:
                        assert not literal
                        break
                    m = widened
                else:
                    raise TimeoutError('Tiny incremental solve')
            else:
                assert not literal and not solver.solve()
        details[name] = dict(literal_candidates=count, projected_checks=compared, core_steps=core_steps)

    # Six cards give enough distinct alternatives to place a pinned move below
    # rank 128 and exercise every widening through release.
    n = 6
    q6 = list(range(n))
    rows6 = [q6.copy(), [1, 0, 2, 3, 4, 5]]
    body6 = [[0, 1, 0], [1, 0, 1]]
    deep = packet_for(n, body6, q6, rows6, names=[[i, i] for i in range(n)],
                      moves=list(enumerate(rows6)))
    menu6 = [list(row) for row in permutations(range(n))
             if sum(i != j for i, j in enumerate(row)) <= 4]
    ranking6 = [menu6, [row for row in menu6 if row != rows6[1]] + [rows6[1]]]
    literal, tested = legal_keys(deep, list(map(tuple, menu6)), stop)
    assert tested == len(literal) == 1 and len(menu6) > 128
    deep_check = []
    with Cadical300() as solver:
        pool, gates, _ = prepare(solver, deep, ranking6)
        m = [2, 2]
        for cap in LEVELS[:-1]:
            assert m == [2, cap] and awake() < stop
            active = active_gates(gates, m)
            assert not solver.solve(assumptions=list(active))
            core = solver.get_core()
            assert [active[lit] for lit in core] == [1]
            assert not solver.solve(assumptions=core)
            # Leave the non-core cut active; releasing the returned cut repairs
            # this contradiction and the only projected key is the pinned key.
            assert solver.solve(assumptions=[gates[0][2]])
            assert witness(pool, ProjectedModel(FixedValues(solver)), deep)['T'] == rows6
            widened = next_cutoffs(m, [1])
            deep_check.append(dict(m=m, core=[1], m_after=widened))
            m = widened
        assert m == [2, None]
        assert solver.solve(assumptions=list(active_gates(gates, m)))
    run = search(deep, ranking6, stop, lambda row: None)
    assert run['status'] == 'SAT' and run['final_m'] == [2, None]
    assert [step['core_rows'] for step in run['rounds']] == [[1]] * 4 + [None]
    assert replay(pinned, dict(q=q, T=rows, plaintext=text), 'W4') == 2
    assert replay(hidden, dict(q=q5, T=rows5, plaintext=[[0, 1, 1], [1, 0, 1]]), 'W4') == 2
    return dict(status='PASS', cases=details, four_widenings=deep_check,
                deep_planted_rank=len(menu6), known_key_messages=6, duplicate_keys=0)
