"""Check class-selector semantics and replay practice keys in bounded children."""
from array import array
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from ct1544_worker import ARM, ClauseDigest, add_equalities, matches
from ds1484_checks import banks, brute, signature
from ds1484_packets import encrypt, replay
from kn25_1493_checks import assumptions, extract
import kn25_1493_eager as eager
from lf1458_family import make_context
from sc1409_replay_io import Case, read, write
from sc1409_replay_sat import FALSE, awake
from sc1409_sat import FixedValues, SEED
from sc1556_solver import RetractionSolver, add_classes, class_pairs, local_case, mask, partition_spec, OUT
from st1555_checks import Fanout, specialize


class Tail:
    def __init__(self):
        self.clauses = []

    def add_clause(self, clause):
        self.clauses.append(tuple(clause))


def tail_capture(model, operation, *args, extra=()):
    formula = model.formula
    variables, clauses, literals = formula.variables, formula.clauses, formula.literals
    previous = formula.solver
    tail = Tail()
    formula.solver = Fanout(tail, *extra)
    result = operation(model, *args)
    formula.solver = previous
    formula.variables, formula.clauses, formula.literals = variables, clauses, literals
    formula.by_family.pop('copy_ties', None)
    return tail.clauses, result


def reduced(clauses, enabled):
    satisfied = {-lit for lit in enabled}
    return [tuple(lit for lit in clause if lit not in satisfied)
            for clause in clauses if not any(lit in enabled for lit in clause)]


def compare_tail(base, reduced_tail, hard_tail, expected):
    assert Counter(reduced_tail) == Counter(hard_tail)
    sink = ClauseDigest()
    sink.hash, sink.buffer = base.hash.copy(), array('i', base.buffer)
    for clause in reduced_tail:
        sink.add_clause(clause)
    sha = sink.digest()
    return dict(clause_multiset_exact=True, ordered_sha256=sha,
                ordered_sha256_exact=sha == expected['sha256'], reference_sha256=expected['sha256'],
                counts=expected['counts'])


def key_status(model, solver, key, selected):
    given = assumptions(model, key)
    assert FALSE not in given
    result = solver.solve(assumptions=given + selected)
    if result:
        found, _ = extract(model, solver, 'eager')
        assert found == key
    return 'SAT' if result else 'UNSAT'


def wrong(group, text):
    return {pair for pair in class_pairs(group) if text[pair[0][0]][pair[0][1]] != text[pair[1][0]][pair[1][1]]}


def prepared_case(spec):
    return local_case(spec['packet']['path']), read(spec['root']['path'])


def formula(stem, output):
    spec = read(OUT / 'PINS.json')
    entry = spec['cases'][stem]
    case, root = prepared_case(entry)
    classes = read(entry['classes']['path'])
    groups = [row['cells'] for row in classes]
    background = spec['hard_background']
    oracle = read(spec['oracle_partition']['path'])['nonsingleton_classes']
    expected = read('results/softtie360_1555_20261121/STAGE0.json')['formulas'][stem]['formulas']
    base = ClauseDigest()
    with Cadical300() as solver:
        solver.configure({'seed': SEED})
        model = eager.build(Fanout(base, solver), case, root, ARM)
        assert specialize(model, base, groups) == expected['archived_hard_blind']
        assert specialize(model, base, background) == expected['all_off']
        assert specialize(model, base, oracle) == expected['oracle_hard']
        assert expected['all_off']['counts']['clauses'] - expected['untied']['counts']['clauses'] == 702
        hard_tail, _ = tail_capture(model, add_equalities, groups)
        bg_tail, _ = tail_capture(model, add_equalities, background)
        guarded_tail, selectors = tail_capture(model, add_classes, classes, extra=(solver,))
        enabled = set(selectors.values())
        all_on = compare_tail(base, reduced(guarded_tail, enabled), hard_tail, expected['archived_hard_blind'])
        all_off = compare_tail(base, reduced(guarded_tail, {-lit for lit in enabled}), bg_tail,
                               expected['all_off'])
        result = dict(all_on=all_on, all_off=all_off, oracle_hard=expected['oracle_hard'],
                      hard_background_clauses=len(bg_tail), selectors=len(selectors))
        if 'answer' in entry:
            key = read(entry['answer']['path'])
            assert len(replay(case.packet(), key)) == 1027
            assert make_context(case.readers)['encrypt'](key['plaintext'], key, case.n) == case.ciphertext
            wrong_classes = {row['index'] for row in classes if wrong(row['cells'], key['plaintext'])}
            assert wrong_classes and wrong_classes <= selectors.keys()
            planted = {name: key_status(model, solver, key, mask(selectors, drop)) for name, drop in [
                ('all_on', set()), ('all_off', selectors.keys()), ('oracle_wrong_off', wrong_classes)]}
            assert planted == dict(all_on='UNSAT', all_off='SAT', oracle_wrong_off='SAT')
            result.update(planted_key=planted, messages_replayed=9,
                          ordinary_wrong_classes=sorted(wrong_classes),
                          wrong_pairs=sum(len(wrong(group, key['plaintext'])) for group in groups))
    write(output, result)


def toy(output):
    rng = Random(1544007)
    n, a = 7, 2
    slots, readers = list(range(n)), (0, 3)
    background = [[[0, 0], [1, 0]]]
    groups = [*background, [[0, 1], [1, 2]], [[1, 1], [1, 3]]]
    for attempt in range(100):
        moves = [list(rng.choice(rows)) for rows in banks(n, readers)]
        q = rng.sample(slots, n)
        names = {slot: q[slot] for slot in rng.sample(slots, 4)}
        text = [[1, 0], [1, 1, 0, 1]]
        known = [[1, None], [1, None, None, None]]
        case = Case(n, a, names, {0: slots}, encrypt(text, q, moves, readers), known, '-', '-')
        keys = brute(case)
        expected = {bits: {k: plain for k, plain in keys.items()
                           if matches(plain, background + [group for group, on
                                      in zip(groups[1:], bits, strict=True) if on])}
                    for bits in product((False, True), repeat=2)}
        if len({len(v) for v in expected.values()}) >= 3:
            break
    else:
        raise AssertionError('No informative seven-card toy')
    classes = partition_spec(groups, background, [])
    counts = {}
    for bits, want in expected.items():
        seen = {}
        with Cadical300() as solver:
            solver.configure({'seed': SEED})
            model = eager.build(solver, case, toy_root(case), ARM)
            selectors = add_classes(model, classes)
            selected = mask(selectors, {i for i, on in enumerate(bits, 1) if not on})
            while solver.solve(assumptions=selected):
                key, pushes = extract(model, solver, 'eager')
                sig = signature(key['q'], key['T'])
                assert sig not in seen
                seen[sig] = tuple(map(tuple, key['plaintext']))
                model.block(key, pushes)
        assert seen == want
        counts[''.join(str(int(bit)) for bit in bits)] = len(seen)
    # One soft class mixes known letters and shares one selector for two edges.
    case = replace(case, crib=[[1, 0], [1, None, None, None]])
    groups = [[[0, 0], [0, 1], [1, 0], [1, 2]], [[1, 1], [1, 3]]]
    classes = partition_spec(groups, background, [])
    journal = Path(output).with_suffix('.retractions.json')
    with RetractionSolver(classes, journal, awake(), False) as solver:
        solver.configure({'seed': SEED})
        model = eager.build(solver, case, toy_root(case), ARM)
        solver.selectors = add_classes(model, classes)
        assert solver.solve_limited() is None
        assert solver.events[0]['failed_classes'] == [0] and solver.dropped == {0}
        assert solver.solve_limited() is True
    write(output, dict(status='PASS', attempt=attempt, brute_force_keys=counts,
                       hard_edges=1, same_solver_failed_classes=[0], after_retraction='SAT',
                       integrated_adapter=True))


def audit(spec_path, journal, output):
    entry = read(spec_path)
    case, root = prepared_case(entry)
    classes = read(entry['classes']['path'])
    trace = read(journal)
    dropped = {event['index'] for event in trace['events']}
    kept = [row['cells'] if row['index'] not in dropped else [row['cells'][0], *row['hard_members']]
            for row in classes]
    kept = [g for g in kept if len(g) > 1]
    implied = sum(sum(case.crib[b][t] is None for b, t in g) for g in kept
                  if any(case.crib[b][t] is not None for b, t in g))
    result = dict(letters_from_ties_and_crib=implied)
    with Cadical300() as solver:
        solver.configure({'seed': SEED})
        model = eager.build(solver, case, root, ARM)
        add_equalities(model, kept)
        solver.set_phases(model.formula.phases)
        consistent, _ = solver.propagate()
        fixed = model.fixed(FixedValues(solver)) if consistent else None
        result.update(root_fixed=fixed, root_consistent=consistent)
        if 'answer' in entry:
            key = read(entry['answer']['path'])
            text = key['plaintext']
            before_pairs = set().union(*(class_pairs(row['cells']) for row in classes))
            kept_pairs = set().union(*(class_pairs(g) for g in kept))
            before_wrong = set().union(*(wrong(row['cells'], text) for row in classes))
            left = before_wrong & kept_pairs
            status = key_status(model, solver, key, [])
            assert (status == 'SAT') == (not left)
            result.update(planted_key=status, wrong_before=len(before_wrong), wrong_left=len(left),
                          wrong_left_positions=sorted(left), right_lost=len((before_pairs - kept_pairs) - before_wrong))
    write(output, result)


if __name__ == '__main__':
    action, *args = sys.argv[1:]
    {'toy': toy, 'formula': formula, 'audit': audit}[action](*args)
