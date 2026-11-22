"""Physical projection, slot-orientation and known-key checks for repeated blocks."""
import ctypes
from itertools import permutations
from pathlib import Path
import sys

from cf1617_toys import encode, fingerprint, packet
from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase, load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import MovePool, assumptions, build, keys, opening_root, witness
from fm1577_worker import limit_reads
from pysat.solvers import Cadical300
from rw1632_transport import append, link, slot_path
from sc1409_replay_sat import FALSE
from sc1409_sat import CountOnly, Deck, FixedValues, SEED
from wr1580_toys import brute


def as_case(source):
    return LayoutCase(**(source | {field: dict(source[field]) for field in ('names', 'moves')}))


def projected(source, case, reuse, stop):
    found = set()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = build(solver, case, 'W4')
        metrics = append(pool, enforce_fraction=False) if reuse else None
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


def decks_along(reset, rows, body):
    decks = [tuple(reset)]
    for letter in body:
        deck = decks[-1]
        rotated = deck[1:] + deck[:1]
        decks.append(tuple(rotated[old] for old in rows[letter]))
    return decks


def row_values(moves, rows):
    return [move.inverse[new].get((old + 1) % len(row), FALSE)
            for move, row in zip(moves, rows, strict=True) for new, old in enumerate(row)]


def faulty_probe():
    n = 6
    word = [0, 1, 0, 1]
    q = [2, 1, 5, 4, 0, 3]
    rows = [[1, 2, 3, 0, 4, 5], list(range(n))]
    source_slot = 5
    prefix = [1]
    before = [tuple(q), decks_along(q, rows, prefix)[-1]]
    after = [decks_along(deck, rows, word)[-1] for deck in before]
    transport = decks_along(range(n), rows, word)[-1]
    assert transport != decks_along(range(n), rows, word[::-1])[-1]
    transported = transport.index(source_slot)
    target_slot, swap_slot = [i for i in range(n) if i != transported][:2]
    readers = [source_slot, target_slot]
    crib = [word + [1], prefix + word + [1]]
    source = packet(q, rows, readers, crib)
    case = as_case(source)
    assert before[0][source_slot] != before[1][source_slot]
    positions = [(0, 0), (1, len(prefix))]
    plan = dict(word=word, start_slot=source_slot, end_slot=target_slot,
                occurrences=[[m, start, before[m][source_slot], after[m][target_slot]]
                             for m, start in positions])
    assert all(first != last for _, _, first, last in plan['occurrences'])
    corrupted = list(after[1])
    corrupted[transported], corrupted[swap_slot] = corrupted[swap_slot], corrupted[transported]
    assert corrupted[target_slot] == after[1][target_slot]
    paths = [[(m, i) for i in range(len(line) + 1)] for m, line in enumerate(crib)]
    root = opening_root(case, 'W4')
    assert root['status'] == 'ROOT_COMPLETE'

    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        _, moves = keys(formula, case, root['root_domains'], 'W4')
        rows_fixed = row_values(moves, rows)
        assert FALSE not in rows_fixed
        # Check every endpoint at positive and negative polarity. Reverse
        # reader traversal must undo the ordered, noncommuting word.
        queries = []
        for anchor in range(n):
            queries += [(lit, site == transport.index(anchor)) for site, lit in
                        enumerate(slot_path(formula, moves, word, anchor))]
            queries += [(lit, site == transport[anchor]) for site, lit in
                        enumerate(slot_path(formula, moves, word, anchor, backward=True))]
        assert solver.solve(assumptions=rows_fixed)
        for lit, expected in queries:
            assert not solver.solve(assumptions=[*rows_fixed, -lit if expected else lit])

        decks = {node: Deck(formula, n) for m, start in positions
                 for node in ((m, start), (m, start + len(word)))}

        def fixed_decks(ends):
            return [bit if glyph >> offset & 1 else -bit
                    for m, start in positions
                    for node, state in (((m, start), before[m]), ((m, start + len(word)), ends[m]))
                    for slot, glyph in enumerate(state)
                    for offset, bit in enumerate(decks[node].bits(slot))]

        planted = rows_fixed + fixed_decks(after)
        faulty = rows_fixed + fixed_decks([after[0], corrupted])
        assert solver.solve(assumptions=planted) and solver.solve(assumptions=faulty)
        # The row and first occurrence alone allow the faulty second deck.
        link(formula, moves, decks, paths, plan | dict(occurrences=plan['occurrences'][:1]), {})
        assert solver.solve(assumptions=planted) and solver.solve(assumptions=faulty)
        link(formula, moves, decks, paths, plan, {})
        assert solver.solve(assumptions=planted) and not solver.solve(assumptions=faulty)
    return dict(cards=n, word=word, rows=rows, occurrences=plan['occurrences'],
                forward_and_inverse_slot_queries=len(queries), pull=transport,
                before=before, planted_end=after, faulted_second_end=corrupted,
                faulty_accepted_with_first_only=True, faulty_rejected_with_both=True,
                planted_survived=True)


def exhaustive(stop):
    fixtures = []
    for n in (4, 5, 6):
        q = list(range(2, n)) + [0, 1]
        cycle = [1, 2, 3, 0, *range(4, n)]
        identity = list(range(n))
        text = [[0, 1] * 5 + [0], [1] + [0, 1] * 4 + [0], [0] * 6 + [1, 0, 1]]
        for label, rows in [('advance', [identity, identity]), ('cycle', [cycle, identity])]:
            source = packet(q, rows, [n - 1, n - 2], text)
            fixtures.append((f'{n}-{label}', source, rows))
            if label == 'cycle':
                fixed = source | dict(names=[[1, q[1]]], moves=[[0, cycle]])
                fixtures.append((f'{n}-fixed-cycle', fixed, rows))
    bad = packet([2, 0, 1, 3], [[1, 2, 3, 0], [0, 1, 2, 3]], [3, 1],
                 [[0, 1] * 3, [0, 1] * 3])
    bad['ciphertext'][1][0] = (bad['ciphertext'][1][0] + 1) % 4
    fixtures.append(('reset-contradiction', bad, None))
    details = {}
    overlaps = 0
    cycle_cases_with_reuse = 0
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
        reused, metrics = projected(source, case, True, stop)
        assert stock == reused == expected, (label, len(stock), len(reused), len(expected))
        for plan in metrics['selection']:
            word = plan['word']
            local = [(m, start) for m, start, _, _ in plan['occurrences']]
            overlaps += sum(m == j and 0 < t - s < len(word)
                            for m, s in local for j, t in local)
        cycle_cases_with_reuse += int('cycle' in label and metrics['words'] > 0)
        details[label] = dict(cards=n, legal_rows=len(universe), row_tuples=len(universe)**case.a,
                              projected_keys=len(expected), words=metrics['words'],
                              occurrences=metrics['occurrences'], clauses=metrics['added']['clauses'])
    assert overlaps and cycle_cases_with_reuse
    return dict(projected_sets=details, same_word_overlaps=overlaps,
                four_cycle_cases_with_reuse=cycle_cases_with_reuse, fault_probe=faulty_probe())


def plan(prefix_path):
    case = load_case(prefix_path)
    pool = MovePool(MeteredFormula(CountOnly()), case, opening_root(case, 'W4'), 'W4')
    assert pool.names is not None and not case.names and not case.moves
    return append(pool)


def known(prefix_path, full_path, answer_path):
    source, full, answer = map(read, (prefix_path, full_path, answer_path))
    case = load_case(prefix_path)
    assert answer['readers'] == source['sites'] == full['sites']
    key = {field: answer[field] for field in ('q', 'T', 'plaintext')}
    assert encode(key['q'], key['T'], case.readers, key['plaintext']) == full['ciphertext']
    assert replay(full, key, 'W4') == len(case.crib)
    assert [body[:len(crib)] for body, crib in zip(key['plaintext'], case.crib, strict=True)] == case.crib
    assert replay(source, key | dict(plaintext=case.crib), 'W4') == len(case.crib)
    assert encode(key['q'], key['T'], case.readers, case.crib) == case.ciphertext
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = build(solver, case, 'W4')
        metrics = append(pool)
        selected = assumptions(pool, key['q'], key['T'])
        assert FALSE not in selected
        assert solver.solve(assumptions=selected)
        got, _ = witness(pool, ProjectedModel(FixedValues(solver)))
        assert fingerprint(got) == fingerprint(key) and got['plaintext'] == case.crib
        decisions = solver.accum_stats()['decisions']
    return dict(exact_prefix_messages=len(case.crib), exact_full_messages=len(case.crib),
                known_letters=sum(map(len, case.crib)), sat_decisions=decisions, **metrics)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, mode, *args = sys.argv[1:]
    output, paths = Path(out), list(map(Path, args))
    limit_reads([output, output.with_suffix('.json.tmp'), *paths])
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
