"""Compare frequent-pin projections and conflict cores with literal tiny keys."""

from itertools import permutations
from random import Random

from cg1426_pool import ProjectedModel
from cg1689_checks import legal_keys, restrict_keys
from cg1689_sat import active_gates
from ef1662_checks import shuffles
from fm1577_common import awake
from fm1577_encoding import assumptions
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues
from sf1683_checks import packet_for
from sf1692_pins import frequent_rows, prepare_pins, release, search
from tr1687_sat import witness


def restrict_pins(keys, rankings, rows):
    return {key: text for key, text in keys.items()
            if all(key[1][row] == tuple(rankings[row][0]) for row in rows)}


def enumerate_keys(packet, rankings, selected, fixed, stop):
    found = {}
    with Cadical300() as solver:
        pool, _, pins, _ = prepare_pins(solver, packet, rankings, selected)
        if pool.names is None:
            assert not solver.solve()
            return found
        active = list(pins) if fixed else []
        values = ProjectedModel(FixedValues(solver))
        while awake() < stop:
            if not solver.solve(assumptions=active):
                return found
            key = witness(pool, values, packet)
            projected = tuple(key['q']), tuple(map(tuple, key['T']))
            assert projected not in found
            found[projected] = tuple(map(tuple, key['plaintext']))
            block = assumptions(pool, key['q'], key['T'])
            assert FALSE not in block
            pool.formula.add(*(-lit for lit in block if lit != TRUE))
    raise TimeoutError('Tiny puzzle enumeration')


def audit_cores(packet, rankings, selected, literal, stop):
    with Cadical300() as solver:
        pool, gates, pins, _ = prepare_pins(solver, packet, rankings, selected)
        if pool.names is None:
            assert not literal
            return []
        cutoffs = [2] * packet['a']
        checks = []
        while awake() < stop:
            cuts = active_gates(gates, cutoffs)
            active = [*pins, *cuts]
            sat = solver.solve(assumptions=active)
            expected = restrict_pins(restrict_keys(literal, rankings, cutoffs),
                                     rankings, pins.values())
            assert sat == bool(expected)
            if sat:
                witness(pool, ProjectedModel(FixedValues(solver)), packet)
                return checks
            failed = solver.get_core() or []
            assert set(failed).issubset(active)
            assert not solver.solve(assumptions=failed)
            core_m = [None] * packet['a']
            for gate in failed:
                if gate in cuts:
                    core_m[cuts[gate]] = cutoffs[cuts[gate]]
            core_pins = [pins[gate] for gate in failed if gate in pins]
            assert not restrict_pins(restrict_keys(literal, rankings, core_m), rankings, core_pins)
            new_m, new_pins, dropped, rows = release(cutoffs, pins, failed, cuts)
            assert dropped == sorted(core_pins)
            if dropped:
                assert new_m == cutoffs
            checks.append(dict(core_cut_rows=rows, core_pins=core_pins, pins_dropped=dropped,
                               cutoffs_before=cutoffs, cutoffs_after=new_m))
            if not failed:
                assert not literal
                return checks
            cutoffs, pins = new_m, new_pins
    raise TimeoutError('Tiny puzzle core audit')


def check(stop):
    q = [2, 0, 3, 1]
    rows = [[1, 0, 2, 3], [1, 3, 0, 2]]
    text = [[0, 0, 1, 0, 1], [1, 1, 0, 1, 0]]
    q5 = [4, 2, 0, 1, 3]
    rows5 = [[2, 1, 4, 3, 0], list(range(5))]
    hidden = packet_for(5, [[0, 1, 1], [1, 0, 1]], q5, rows5,
                        names=[[0, 4]], moves=[[0, rows5[0]]])
    hidden['crib'][0][-1] = None
    simple = packet_for(4, text, q, rows, names=[[0, q[0]]], moves=list(enumerate(rows)))
    cases = [('unused', packet_for(4, [[0], [1]], q, rows)), ('forced_pin_release', simple),
             ('hidden', hidden), *((name, packet) for name, packet, _ in shuffles())]
    rng = Random(1692001)
    details = {}
    for name, packet in cases:
        menu = [row for row in permutations(range(packet['n']))
                if sum(i != old for i, old in enumerate(row)) <= 4]
        rankings = [[list(row) for row in rng.sample(menu, len(menu))]
                    for _ in range(packet['a'])]
        literal, count = legal_keys(packet, menu, stop)
        if name == 'forced_pin_release':
            for x, row in enumerate(rows):
                rankings[x].remove(row)
                rankings[x].insert(1 if x == 0 else 0, row)
        selected = frequent_rows(packet['crib'], 2)
        pinned = restrict_pins(literal, rankings, selected)
        assert enumerate_keys(packet, rankings, selected, True, stop) == pinned
        assert enumerate_keys(packet, rankings, selected, False, stop) == literal
        cores = audit_cores(packet, rankings, selected, literal, stop)
        details[name] = dict(literal_candidates=count, pinned_keys=len(pinned),
                             all_released_keys=len(literal), checked_cores=cores)

    mixed = release([2, 2], {8: 0}, [8, 9], {9: 1})
    assert mixed == ([2, 2], {}, [0], [1])
    for name, packet in cases:
        if name != 'forced_pin_release':
            continue
        assert details[name]['checked_cores'][0]['pins_dropped'] == [0]
        ranked = [[rows[0][::-1], rows[0]], [rows[1]]]
        run = search(packet, ranked, 2, stop, lambda snapshot: None)
        assert run['status'] == 'SAT' and run['pins_remaining'] == [1]
        assert run['rounds'][0]['pins_dropped'] == [0] and run['final_m'] == [2, 2]
    assert frequent_rows([[2, 1, 0, None], [2, 0, 1, 2]], 3) == [2, 0, 1]
    return dict(status='PASS', cases=details, duplicate_keys=0,
                mixed_core_defers_widening=True, frequency_tie_order='ascending row')
