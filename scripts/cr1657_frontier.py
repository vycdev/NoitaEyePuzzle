"""Reconstruct the 1654 replay trace and audit explicit cube assignments."""
from collections import Counter
from itertools import product

from cb1654_worker import Deadline, MARGIN, child_lookahead, partition
from ck1571_transport import CheckedCadical
from cu1651_worker import bounded, eager_pool, lookahead, support
from fm1577_common import awake
from sc1409_sat import SEED


def literals(plan):
    return [row['literal'] for row in plan]


def record(group, path, method, **details):
    return dict(group=group, path=list(path), method=method, **details)


def audit(snapshot):
    """Expand all local assignments, check exclusive coverage, and roll up roots."""
    groups = snapshot['groups']
    assert groups and [g['id'] for g in groups] == list(range(len(groups)))
    groups_seen = set()
    locations = {g['id']: {} for g in groups}
    open_paths = []
    depth_counts = {}

    def carry(row, label):
        group = row['group']
        path = tuple(row['path'])
        assert path not in locations[group]
        locations[group][path] = label

    for row in snapshot['closed_assignments']:
        carry(row, 'refuted')
    for row in snapshot['open_assignments']:
        carry(row, 'open')
    for row in snapshot.get('witness_assignments', []):
        carry(row, 'solved')
    for group in groups[1:]:
        carry(record(group['parent_group'], group['parent_cube'], 'split'), group['id'])

    def visit(index, prefix, depth):
        assert index not in groups_seen
        groups_seen.add(index)
        group = groups[index]
        assert tuple(group['parent_cube']) == prefix and group['depth'] == depth
        split = literals(group['split_variables'])
        assert len({abs(x) for x in prefix + tuple(split)}) == len(prefix) + len(split)
        rows = locations[index]
        expanded = {}
        for path, state in rows.items():
            assert path[:len(prefix)] == prefix
            suffix = path[len(prefix):]
            assert list(map(abs, suffix)) == list(map(abs, split[:len(suffix)]))
            assert len(suffix) == len(split) or state == 'refuted'
            for signs in product(*[(-x, x) for x in split[len(suffix):]]):
                leaf = path + signs
                assert leaf not in expanded, ('overlap', index, leaf)
                expanded[leaf] = state
        expected = (prefix + suffix for suffix in product(*[(-x, x) for x in split]))
        states = Counter()
        rolled = Counter()
        for leaf in expected:
            assert leaf in expanded, ('gap', index, leaf)
            state = expanded[leaf]
            if isinstance(state, int):
                assert groups[state]['parent_group'] == index
                children = visit(state, leaf, depth+1)
                states['resplit'] += 1
                rolled['solved' if children['solved'] else 'open' if children['open'] else 'refuted'] += 1
            else:
                if state == 'open':
                    open_paths.append((index, leaf))
                states[state] += 1
                rolled[state] += 1
        assert sorted(value for value in rows.values() if isinstance(value, int)) == sorted(group['children'])
        assert len(expanded) == group['leaves'] == 1 << len(split)
        assert states['refuted'] == group['refuted']
        assert states['solved'] == group['solved']
        assert sum(state == 'refuted' for state in rows.values()) == group['refuted_prefixes']
        depth_counts.setdefault(depth, Counter()).update(states)
        return rolled

    assert groups[0]['parent_group'] is None
    root = visit(0, (), 0)
    assert len(groups_seen) == len(groups)
    return open_paths, {k: root[k] for k in ('refuted', 'solved', 'open')}, {
        k: {s: v[s] for s in ('refuted', 'solved', 'open', 'resplit')}
        for k, v in sorted(depth_counts.items())
    }


def reconstruct(packet, original, stop, publish):
    """Repeat the recorded solver calls, using the trace instead of timing for splits."""
    groups, levels = original['groups'], original['levels']
    closures, rebuild_group_stats = [], {}
    began = awake()

    def guard():
        if awake() >= stop - MARGIN:
            raise Deadline('Reconstruction reached its cap')

    def split(solver, pool, group, plan):
        index, path = group['id'], tuple(group['parent_cube'])
        assert literals(plan) == literals(group['split_variables'])
        assert [(r['letter'], r['site'], r['score'], list(r['propagated'])) for r in plan] == [
            (r['letter'], r['site'], r['score'], r['propagated']) for r in group['split_variables']]
        assert all(support(pool, row['letter'], row['site']) == row['literal'] for row in plan)
        leaves, dropped, probes = partition(solver, path, plan, guard)
        unit_count = (1 << len(plan)) - len(leaves)
        assert unit_count == group['unit_refuted'] and probes == group['unit_probes']
        rebuild_group_stats[index] = [unit_count, len(dropped)]
        closures.extend(record(index, p, 'propagation') for p in dropped)
        return [(index, p) for p in leaves]

    def progress(round_number, tried):
        publish(dict(status='RUNNING', round=round_number, tried_in_round=tried,
                     recorded_refutations=len(closures), awake_seconds=awake()-began))

    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = eager_pool(solver, packet)
        solver.set_phases(pool.formula.phases)
        assert pool.formula.counts() == original['initial_cnf']
        plan, _ = lookahead(solver, pool) if solver.propagate()[0] else ([], {})
        remaining = split(solver, pool, groups[0], plan)
        for offset, row in enumerate(levels):
            index, depth, budget = (row[k] for k in ('round', 'depth', 'conflict_budget'))
            assert index == offset+1 and row['solved'] == 0
            entered, later, counts = len(remaining), [], Counter()
            assert row['tried'] <= entered
            assert row['tried'] == entered or offset == len(levels)-1
            start_conflicts = solver.accum_stats()['conflicts']
            for trial, (gid, path) in enumerate(remaining[:row['tried']], 1):
                guard()
                assert groups[gid]['depth'] == depth
                found = bounded(solver, pool, path, budget)
                assert found is not True, ('unexpected replay SAT', index, gid, path)
                if found is False:
                    counts['refuted'] += 1
                    closures.append(record(gid, path, 'conflicts', round=index, budget=budget))
                    rebuild_group_stats[gid][0] += 1
                    rebuild_group_stats[gid][1] += 1
                else:
                    counts['deferred'] += 1
                    later.append((gid, path))
                if trial % 25 == 0:
                    progress(index, trial)
            conflicts = solver.accum_stats()['conflicts'] - start_conflicts
            assert (counts['refuted'], counts['deferred'], conflicts) == (
                row['refuted'], row['deferred'], row['conflicts']), (index, counts, conflicts, row)
            assert not row.get('lookahead_refuted') and not row.get('no_fresh_indicator')
            scheduled = [group for group in groups[1:] if group['trigger_round'] == index]
            if scheduled:
                assert row['refuted'] == 0 and budget == 2048 and row['tried'] == entered
                assert all(group['stall_seconds'] >= 60 for group in scheduled)
                # Follow the historical split order. Each lookahead can affect the shared solver.
                replacements = {}
                for group in scheduled:
                    identity = group['parent_group'], tuple(group['parent_cube'])
                    assert identity in later and identity not in replacements
                    child, consistent = child_lookahead(solver, pool, identity[1], guard)
                    assert consistent
                    replacements[identity] = split(solver, pool, group, child)
                later = [leaf for parent in later for leaf in replacements.get(parent, [parent])]
            remaining = later + remaining[row['tried']:]
            progress(index, row['tried'])
        stats = solver.accum_stats()
        assert stats == original['sat'], (stats, original['sat'])

    assert len(rebuild_group_stats) == len(groups)
    for group in groups:
        assert rebuild_group_stats[group['id']] == [group['refuted'], group['refuted_prefixes']]
    recovered = original | dict(status='PASS', closed_assignments=closures,
                               open_assignments=[record(g, p, 'open') for g, p in remaining])
    assignments, root, depths = audit(recovered)
    assert assignments == remaining
    assert root == original['root'] == dict(refuted=1017, solved=0, open=7)
    assert len(assignments) == 123
    for depth, row in depths.items():
        assert all(row[key] == original['partition_depths'][str(depth)][key] for key in row)
    recovered['reconstruction'] = dict(rounds=len(levels), cnf_matches=True, sat_stats_match=True,
                                       root=root, depth_counts=depths, awake_seconds=awake()-began)
    return recovered
