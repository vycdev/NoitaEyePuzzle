"""Audit selector-guarded direct copy pairs on synthetic practice packets."""
from array import array
from collections import defaultdict, deque
from itertools import combinations, product
from random import Random
from unittest.mock import patch
import sys

from st1555_run import CORE, DEV, LANE3, WORK, OUT, read, verify, write


def pairs(groups):
    return {tuple(pair) for group in groups for pair in combinations(map(tuple, group), 2)}


def closure(lengths, edges):
    parent = {(b, t): (b, t) for b, n in enumerate(lengths) for t in range(n)}

    def find(cell):
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for a, b in edges:
        a, b = find(tuple(a)), find(tuple(b))
        parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for cell in parent:
        groups[find(cell)].append(list(cell))
    return sorted(groups.values())


def edges(window):
    for offset in range(window['n']):
        yield ((window['i'], window['s'] + offset), (window['j'], window['t'] + offset))


def branch_witness(pair, windows, background, holes):
    graph = defaultdict(dict)
    for a, b in background:
        a, b = tuple(a), tuple(b)
        graph[a][b] = graph[b][a] = None
    for w in windows:
        for a, b in edges(w):
            if a not in holes and b not in holes and b not in graph[a]:
                graph[a][b] = graph[b][a] = w['id']
    a, b = pair
    queue = deque([a])
    found = {a: []}
    while b not in found:
        node = queue.popleft()
        for dest, window in graph[node].items():
            if dest not in found:
                found[dest] = [*found[node], [node, dest, window]]
                queue.append(dest)
    return found[b]


def direct_support(lengths, core, windows, background, repairs):
    core_pairs = pairs(core)
    # An asserted direct equality outside the core already violates the
    # all-on contract. Use every eligible direct pair to obtain an upper bound.
    window_pairs = {w['id']: [pair for pair in edges(w) if pair in core_pairs] for w in windows}
    direct = closure(lengths, [*background, *(pair for group in window_pairs.values() for pair in group)])
    direct_pairs = pairs(direct)
    assert direct_pairs <= core_pairs
    missing = sorted(core_pairs - direct_pairs)
    witness = None
    if missing:
        paths = {}
        for index, repair in enumerate(repairs):
            path = branch_witness(missing[0], windows, background, set(map(tuple, repair)))
            paths.setdefault(repr(path), dict(repair_index=index, repair=repair, path=path))
        witness = dict(pair=missing[0], distinct_paths=len(paths), examples=list(paths.values())[:3])
    return dict(detected_windows=len(windows), window_pairs=window_pairs, frozen_pairs=len(core_pairs),
                direct_pairs=len(direct_pairs), core_classes=len(core), direct_classes=len(direct),
                missing_pairs=missing, example=witness, direct_closure_match=direct == core)


def blind(cipher_path, output, archived_path):
    sys.path.insert(0, str(WORK / 'replay/scripts'))
    import tk1310_calibrate as frozen

    cipher = read(cipher_path)
    archived = read(archived_path)
    assert list(map(len, cipher)) == archived['lengths'] == frozen.L
    original = frozen.Instance.solve
    repairs = []

    def capture(instance, *args, **kwargs):
        solved = original(instance, *args, **kwargs)
        repairs.extend(solved['optimal_sets'])
        return solved

    with patch.object(frozen.Instance, 'solve', capture):
        status, partitions, windows = frozen.blind(cipher, 1553000)
    assert repairs and frozen.sha(repairs) == status['alternatives_sha256']
    tracked = archived['nonsingleton_classes']
    core = partitions['b_intersection']
    background = frozen.geometry()['S3']['fixed_background']
    write(output, dict(pipeline={key: status[key] for key in ('minimum', 'alternatives', 'enumeration',
                                                            'alternatives_sha256')},
                       archived_classes=tracked, background=background,
                       background_pairs=len(pairs(closure(frozen.L, background))),
                       frozen_partition_match=[g for g in core if len(g) > 1] == tracked,
                       **direct_support(frozen.L, core, windows, background, repairs)))


def guard_windows(model, background, windows):
    from ct1544_worker import add_equalities
    from sc1409_replay_sat import FALSE

    add_equalities(model, [group for group in background if len(group) > 1])
    formula = model.formula
    with formula.section('window_selectors'):
        selectors = {int(index): formula.fresh() for index in windows}
        for index, members in windows.items():
            for (i, s), (j, t) in members:
                left = model.letters[model.paths[i][s + 1]]
                right = model.letters[model.paths[j][t + 1]]
                for letter in sorted(left.keys() | right.keys()):
                    formula.equality(selectors[int(index)], left.get(letter, FALSE), right.get(letter, FALSE))
    return selectors


def toy(output):
    from dataclasses import replace
    from pysat.solvers import Cadical300
    from cl1466_checks import toy_root
    from ct1544_worker import ARM, matches
    from ds1484_checks import banks, brute, signature
    from ds1484_packets import encrypt
    from kn25_1493_checks import extract
    import kn25_1493_eager as eager
    from sc1409_replay_io import Case

    rng = Random(1544007)
    n, a = 7, 2
    slots, readers = list(range(n)), (0, 3)
    windows = {0: [[(0, 1), (1, 2)]], 1: [[(1, 0), (1, 1)]]}
    for attempt in range(100):
        moves = [list(rng.choice(rows)) for rows in banks(n, readers)]
        q = rng.sample(slots, n)
        names = {slot: q[slot] for slot in rng.sample(slots, 4)}
        text = [[1, 0], [1, 1, 0]]
        known = [[1, None], [1, None, None]]
        case = Case(n, a, names, {0: slots}, encrypt(text, q, moves, readers), known, '-', '-')
        untied = brute(case)
        if any(not matches(plain, windows[0] + windows[1]) for plain in untied.values()):
            break
    else:
        raise AssertionError('No informative toy')
    counts = {}
    for mask in product((False, True), repeat=len(windows)):
        active = [edge for i, enabled in enumerate(mask) if enabled for edge in windows[i]]
        expected = {key: plain for key, plain in untied.items() if matches(plain, active)}
        actual = {}
        with Cadical300() as solver:
            model = eager.build(solver, case, toy_root(case), ARM)
            selectors = guard_windows(model, [], windows)
            given = [sel if mask[i] else -sel for i, sel in selectors.items()]
            while solver.solve(assumptions=given):
                key, pushes = extract(model, solver, 'eager')
                sig = signature(key['q'], key['T'])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key['plaintext']))
                model.block(key, pushes)
        assert actual == expected
        counts[''.join(str(int(bit)) for bit in mask)] = len(actual)
    # Limited solving reports the failed assumption and the same instance can
    # accept another assignment after that selector is switched off.
    with Cadical300() as solver:
        case = replace(case, crib=[[1, 0], [1, None, None]])
        model = eager.build(solver, case, toy_root(case), ARM)
        selectors = guard_windows(model, [], {0: [[(0, 0), (0, 1)]], 1: [[(0, 0), (1, 0)]]})
        assert solver.solve_limited(assumptions=list(selectors.values())) is False
        assert solver.get_core() == [selectors[0]]
        assert solver.solve_limited(assumptions=[-selectors[0], selectors[1]]) is True
    write(output, dict(status='PASS', attempt=attempt, brute_force_key_counts=counts,
                       incremental_failed_core_size=1, retest_after_retraction='SAT'))


class Fanout:
    def __init__(self, *sinks):
        self.sinks = sinks

    def add_clause(self, clause):
        for sink in self.sinks:
            sink.add_clause(clause)

    def set_phases(self, phases):
        for sink in self.sinks:
            sink.set_phases(phases)


def specialize(model, base, classes):
    from ct1544_worker import ClauseDigest, add_equalities

    sink = ClauseDigest()
    sink.hash, sink.buffer = base.hash.copy(), array('i', base.buffer)
    previous = model.formula.solver
    variables, clauses, literals = (model.formula.variables, model.formula.clauses, model.formula.literals)
    model.formula.solver = sink
    add_equalities(model, [group for group in classes if len(group) > 1])
    result = dict(sha256=sink.digest(), counts=model.formula.counts())
    model.formula.solver = previous
    model.formula.variables, model.formula.clauses, model.formula.literals = variables, clauses, literals
    model.formula.by_family.pop('copy_ties', None)
    return result


def archived_support(label, lengths, row):
    stage = read(DEV / 'STAGE1.json')
    tag = label.removesuffix('-360')
    receipt = (stage['shuffles']['en0'] if label.endswith('-shuffle') else stage['plants'][tag])
    spec = receipt['blind_raw']
    raw = read(verify(dict(spec, path=str(LANE3 / spec['path'])))['path'])
    assert [g for g in raw['groups'] if len(g) > 1] == row['archived_classes']
    # Recompute the exact historical intersection from the archived repair list.
    # Time-capped live replays can admit more or fewer repairs on this host.
    background, windows, repairs = row['background'], raw['windows'], raw['repairs']
    labels = {(b, t): 0 for b, n in enumerate(lengths) for t in range(n)}
    window_edges = [pair for w in windows for pair in edges(w)]
    for repair in repairs:
        holes = set(map(tuple, repair))
        branch = closure(lengths, [*background, *(edge for edge in window_edges
                                                  if edge[0] not in holes and edge[1] not in holes)])
        labels = {tuple(cell): (labels[tuple(cell)], index) for index, group in enumerate(branch) for cell in group}
        partition = {key: i for i, key in enumerate(dict.fromkeys(labels.values()))}
        labels = {cell: partition[key] for cell, key in labels.items()}
    classes = defaultdict(list)
    for cell, class_id in sorted(labels.items()):
        classes[class_id].append(list(cell))
    assert sorted(classes.values()) == raw['groups']
    support = direct_support(lengths, raw['groups'], windows, background, repairs)
    support.update(archived_repair_list=spec, archived_repairs=len(repairs),
                   archived_intersection_recomputed=True)
    return support


def archived_closure_receipt(label, output):
    row = read(WORK / 'windows' / f'{label}.json')
    case = read(WORK / 'inputs' / f'{label}.cipher.json')
    support = archived_support(label, list(map(len, case)), row)
    support.pop('window_pairs')
    write(output, support)


def formula_check(label, output):
    from pysat.solvers import Cadical300
    from cl1466_engine import load_case
    from ct1544_worker import ARM, ClauseDigest
    from ds1484_packets import replay
    from kn25_1493_checks import assumptions, extract
    import kn25_1493_eager as eager
    from lf1458_family import make_context
    from sc1409_replay_sat import FALSE
    from sc1409_sat import SEED

    spec = read(OUT / 'PINS.json')['cases'][label]
    case = load_case(spec['packet']['path'])
    root = read(spec['root']['path'])
    row = read(WORK / 'windows' / f'{label}.json')
    lengths = list(map(len, case.ciphertext))
    background = closure(lengths, row['background'])
    original_support = archived_support(label, lengths, row)
    direct_live = closure(lengths, [*row['background'], *(pair for group in row['window_pairs'].values()
                                                        for pair in group)])
    direct_archive = closure(lengths, [*row['background'], *(pair for group in original_support['window_pairs'].values()
                                                           for pair in group)])
    oracle = read(CORE / 'CORE_TIES.json')['nonsingleton_classes']
    sink = ClauseDigest()
    with Cadical300() as solver:
        solver.configure({'seed': SEED})
        model = eager.build(Fanout(sink, solver), case, root, ARM)
        model.formula.solver = solver
        results = {name: specialize(model, sink, groups) for name, groups in [
            ('untied', []), ('all_off', background), ('archived_hard_blind', row['archived_classes']),
            ('all_on', direct_archive), ('all_on_live', direct_live), ('oracle_hard', oracle)]}
        archived_blind = read(DEV / f'{label.upper()}.json')
        assert results['archived_hard_blind']['counts'] == archived_blind['initial_cnf']
        result = dict(formulas=results, archived_hard_blind_counts_match=True,
                      archived_windows={key: value for key, value in original_support.items() if key != 'window_pairs'},
                      all_on_matches_hard_blind=results['all_on'] == results['archived_hard_blind'],
                      all_off_matches_untied=results['all_off'] == results['untied'],
                      extra_all_off_clauses=results['all_off']['counts']['clauses'] -
                                            results['untied']['counts']['clauses'])
        if 'answer' in spec:
            tag = label.removesuffix('-360')
            archived = read(CORE / 'STAGE0.json')['checks']
            assert results['oracle_hard']['counts'] == archived[f'{tag}-core']['counts']
            assert results['untied']['counts'] == archived[f'{tag}-none']['counts']
            key = read(spec['answer']['path'])
            flat = replay(case.packet(), key)
            assert len(flat) == 1027
            assert make_context(case.readers)['encrypt'](key['plaintext'], key, case.n) == case.ciphertext
            selectors = guard_windows(model, background, original_support['window_pairs'])
            given = assumptions(model, key)
            assert FALSE not in given
            assert solver.solve(assumptions=given + list(selectors.values())) is False
            restore = read(DEV / 'STAGE3.json')['plants'][tag]['one_minimum_deletion']
            kept = [sel if idx not in restore else -sel for idx, sel in selectors.items()]
            assert solver.solve(assumptions=given + kept) is True
            found, _ = extract(model, solver, 'eager')
            assert found == key
            actual_wrong = sorted(pair for pair in pairs(row['archived_classes'])
                                  if key['plaintext'][pair[0][0]][pair[0][1]] != key['plaintext'][pair[1][0]][pair[1][1]])
            known = sum(len(group) for group in background
                        if any(case.crib[b][t] is not None for b, t in group))
            result.update(oracle_and_untied_archived_counts_match=True, all_on_planted_key='UNSAT',
                          restoring_windows=restore, restoring_planted_key='SAT', exact_messages=9,
                          hard_blind_wrong_pairs=len(actual_wrong), implied_letters_from_background=known)
        write(output, result)


if __name__ == '__main__':
    command, *arguments = sys.argv[1:]
    {'blind': blind, 'toy': toy, 'formula': formula_check,
     'archived-closure': archived_closure_receipt}[command](*arguments)
