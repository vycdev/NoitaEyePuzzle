"""Repartition stalled move-support cubes of the eager W4 practice formula."""
from collections import Counter
import ctypes
from dataclasses import dataclass
from itertools import count
from pathlib import Path
import sys
from time import process_time

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cu1651_worker import (CONFLICT_LEVELS, DEPTH, PER_LETTER, TOP_LETTERS, bounded,
                          covered, eager_pool, lookahead, support)
from fm1577_common import awake, read, replay, write
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_prefix import key_projection, restrict_worker

STALL_SECONDS = 60
MARGIN = .4


class Deadline(Exception):
    pass


def child_lookahead(solver, pool, prefix, guard):
    """Apply the root ranking to additional propagation under the parent literals."""
    ok, trail = solver.propagate(assumptions=list(prefix))
    if not ok:
        return [], False
    excluded = {abs(lit) for lit in (*prefix, *trail)}
    frequency = Counter(x for body in pool.case.crib for x in body)
    letters = sorted(frequency, key=lambda x: (-frequency[x], x))[:TOP_LETTERS]
    ranked = []
    for letter in letters:
        for site in range(pool.n):
            guard()
            lit = support(pool, letter, site)
            if abs(lit) == TRUE or abs(lit) in excluded:
                continue
            plus, positive = solver.propagate(assumptions=[*prefix, lit])
            minus, negative = solver.propagate(assumptions=[*prefix, -lit])
            if not (plus and minus):
                continue
            gains = [sum(abs(v) not in excluded for v in branch) for branch in (positive, negative)]
            if min(gains) > 0:
                ranked.append(dict(letter=letter, site=site, literal=lit, propagated=gains,
                                   score=(1 + gains[0]) * (1 + gains[1])))
    counts, chosen = Counter(), []
    for row in sorted(ranked, key=lambda r: (-r['score'], -frequency[r['letter']], r['letter'], r['site'])):
        x = row['letter']
        if counts[x] < PER_LETTER:
            counts[x] += 1
            chosen.append(row)
            if len(chosen) == DEPTH:
                break
    return chosen, True


def partition(solver, prefix, plan, guard):
    """Return disjoint children and disjoint unit-refuted prefixes."""
    splits = [row['literal'] for row in plan]
    survivors, dropped = [], []
    tested = 0

    def visit(suffix):
        nonlocal tested
        guard()
        tested += 1
        path = prefix + suffix
        if not solver.propagate(assumptions=list(path))[0]:
            dropped.append(suffix)
        elif len(suffix) == len(splits):
            survivors.append(path)
        else:
            lit = splits[len(suffix)]
            visit(suffix + (-lit,))
            visit(suffix + (lit,))

    visit(())
    assert len(survivors) + covered(len(splits), dropped) == 1 << len(splits)
    return survivors, [prefix + suffix for suffix in dropped], tested


@dataclass
class Cube:
    path: tuple
    group: int
    ready: float
    round: int = 0
    splittable: bool = True


def search(packet, stop, publish, expected=None):
    began, cpu_began = awake(), process_time()
    state, stage, last = 'RUNNING', 'build', 0.
    groups, levels = [], []
    certificate, verification = None, None
    solved_cube = None
    phases = {}
    last_closure = began

    def guard():
        if awake() >= stop-MARGIN:
            raise Deadline

    def counts(group):
        return group['leaves'] - group['refuted'] - group['solved'] - len(group['children'])

    def totals():
        summary = {}
        rolled = {}
        for group in reversed(groups):
            row = summary.setdefault(group['depth'], Counter())
            row.update(leaves=group['leaves'], refuted=group['refuted'], solved=group['solved'],
                       open=counts(group), resplit=len(group['children']),
                       refuted_prefixes=group['refuted_prefixes'])
            current = Counter(refuted=group['refuted'], solved=group['solved'], open=counts(group))
            for child in group['children']:
                statuses = rolled[child]
                state = 'solved' if statuses['solved'] else 'open' if statuses['open'] else 'refuted'
                current[state] += 1
            rolled[group['id']] = current
        return dict(sorted(summary.items())), rolled.get(0)

    def add_group(parent, path, plan, pruned, probes):
        level = len(plan)
        refuted = covered(level, [p[len(path):] for p in pruned])
        group = dict(id=len(groups), depth=0 if parent is None else groups[parent]['depth']+1,
                     parent_group=parent, parent_cube=path, split_variables=plan,
                     split_at_seconds=awake()-began, leaves=1 << level, children=[],
                     unit_probes=probes, unit_refuted=refuted, refuted=refuted,
                     refuted_prefixes=len(pruned), solved=0)
        groups.append(group)
        if parent is not None:
            groups[parent]['children'].append(group['id'])
        return group

    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = eager_pool(solver, packet)
        solver.set_phases(pool.formula.phases)
        initial = pool.formula.counts()
        phases['build'] = dict(awake_seconds=awake()-began, cpu_seconds=process_time()-cpu_began)
        values = ProjectedModel(FixedValues(solver))

        def snapshot(force=False):
            nonlocal last
            now = awake()
            if not force and now-last < 4:
                return
            last = now
            by_depth, root = totals()
            publish(dict(status=state, stage=stage, elapsed_seconds=now-began,
                         cpu_seconds=process_time()-cpu_began, initial_cnf=initial,
                         sat=solver.accum_stats(), active_letters=sum(map(len, pool.case.crib)),
                         phases=phases, groups=groups, partition_depths=by_depth, root=root,
                         levels=levels, solved_cube=solved_cube, verified_at_awake=verification,
                         last_closure_seconds=last_closure-began if groups else None,
                         peak_rss_bytes=peak_rss(), certificate=certificate))

        def split(path, plan, parent):
            start, cpu = awake(), process_time()
            leaves, pruned, probes = partition(solver, path, plan, guard)
            group = add_group(parent, path, plan, pruned, probes)
            group.update(partition_awake_seconds=awake()-start, partition_cpu_seconds=process_time()-cpu)
            return [Cube(p, group['id'], awake()) for p in leaves]

        try:
            stage = 'lookahead'
            snapshot(True)
            tick = awake()
            plan, look = lookahead(solver, pool) if solver.propagate()[0] else ([], {})
            if expected is not None:
                assert [(r['letter'], r['site'], r['literal']) for r in plan] == [
                    tuple(r) for r in expected], 'step 1651 root order changed'
            phases['lookahead'] = dict(awake_seconds=awake()-tick, plan=plan, **look)
            stage = 'unit_propagation'
            snapshot(True)
            remaining = split((), plan, None)
            last_closure = awake()
            stage = 'conquer'
            snapshot(True)
            for index in count(1):
                if not remaining or solved_cube is not None:
                    break
                rows, later, stalled = {}, [], []
                closures = 0
                for cube in remaining:
                    guard()
                    group = groups[cube.group]
                    budget = CONFLICT_LEVELS[min(cube.round, len(CONFLICT_LEVELS)-1)]
                    key = (group['depth'], budget)
                    if key not in rows:
                        rows[key] = dict(round=index, depth=key[0], conflict_budget=budget, tried=0,
                                         refuted=0, solved=0, deferred=0, conflicts=0,
                                         cpu_seconds=0., awake_seconds=0.)
                        levels.append(rows[key])
                    row = rows[key]
                    start, cpu = awake(), process_time()
                    before = solver.accum_stats()['conflicts']
                    found = bounded(solver, pool, cube.path, budget)
                    row['tried'] += 1
                    if found is False:
                        row['refuted'] += 1
                        group['refuted'] += 1
                        group['refuted_prefixes'] += 1
                    elif found is True:
                        assert all(lit in values for lit in cube.path)
                        candidate = key_projection(pool, values) | dict(plaintext=packet['crib'], sites=packet['sites'])
                        assert replay(packet, candidate, 'W4') == len(pool.case.crib)
                        guard()
                        certificate, verification, solved_cube = candidate, awake(), cube.path
                        row['solved'] += 1
                        group['solved'] += 1
                    else:
                        row['deferred'] += 1
                        cube.round = min(cube.round+1, len(CONFLICT_LEVELS)-1)
                        later.append(cube)
                        if budget == CONFLICT_LEVELS[-1] and cube.splittable:
                            stalled.append(cube)
                    if found is not None:
                        closures += 1
                        last_closure = awake()
                    row['awake_seconds'] += awake()-start
                    row['cpu_seconds'] += process_time()-cpu
                    row['conflicts'] += solver.accum_stats()['conflicts']-before
                    snapshot()
                    if solved_cube is not None:
                        break
                if solved_cube is not None:
                    break

                # No repartition until a full round completes without any closure.
                now = awake()
                replacements, stalled_since = {}, last_closure
                if closures == 0 and now-last_closure >= STALL_SECONDS:
                    for cube in stalled:
                        if now-cube.ready < STALL_SECONDS:
                            continue
                        guard()
                        new_plan, consistent = child_lookahead(solver, pool, cube.path, guard)
                        group = groups[cube.group]
                        if not consistent:
                            group['refuted'] += 1
                            group['refuted_prefixes'] += 1
                            row = rows[group['depth'], CONFLICT_LEVELS[-1]]
                            row['lookahead_refuted'] = row.get('lookahead_refuted', 0)+1
                            last_closure = awake()
                            replacements[cube.path] = []
                        elif new_plan:
                            replacements[cube.path] = split(cube.path, new_plan, cube.group)
                            new_group = groups[-1]
                            new_group['trigger_round'] = index
                            new_group['stall_seconds'] = now-max(stalled_since, cube.ready)
                            if new_group['unit_refuted']:
                                last_closure = awake()
                            snapshot(True)
                        else:
                            cube.splittable = False
                            row = rows[group['depth'], CONFLICT_LEVELS[-1]]
                            row['no_fresh_indicator'] = row.get('no_fresh_indicator', 0)+1
                remaining = [new for cube in later for new in replacements.get(cube.path, [cube])]
            state = 'SAT' if solved_cube is not None else 'UNSAT'
        except Deadline:
            state = 'TIME_CAP'
        snapshot(True)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, deadline, packet, *root = sys.argv[1:]
    output, packet = Path(output), Path(packet)
    expected = Path(root[0]) if root else None
    restrict_worker([packet, output, output.with_suffix('.json.tmp'), *([expected] if expected else [])])
    search(read(packet), float(deadline), lambda row: write(output, row), read(expected) if expected else None)
