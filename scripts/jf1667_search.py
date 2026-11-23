"""Run the step 1662 recursive scheduler on joined practice clauses or a pilot sample."""
from collections import Counter
from copy import deepcopy
import ctypes
from dataclasses import dataclass
from itertools import count
from pathlib import Path
import sys
from time import process_time
from types import SimpleNamespace

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cb1654_worker import Deadline, MARGIN, STALL_SECONDS, child_lookahead, partition
from cr1657_frontier import audit, record
from cu1651_worker import CONFLICT_LEVELS, bounded, covered, eager_pool, support
from fm1577_common import awake, read, replay, write
from jf1667_joint import JointPool, verify_candidate
from sc1409_sat import FixedValues, SEED
from sm1645_prefix import key_projection, restrict_worker

@dataclass
class Cube:
    path: tuple
    group: int
    ready: float
    round: int = 0
    splittable: bool = True
    origin: tuple = ()


def search(packet, full, stop, publish, saved, variant, sample=None):
    began, cpu_began = awake(), process_time()
    state, stage, last = 'RUNNING', 'build', 0.
    groups, levels = deepcopy(saved['groups']), []
    closed, witnessed = list(saved['closed_assignments']), []
    ordered, _, _ = audit(saved)
    rungs = {tuple(row['path']): CONFLICT_LEVELS.index(
        row.get('next_conflict_budget', CONFLICT_LEVELS[-1]))
             for row in saved['open_assignments']}
    if sample is not None:
        cohort = [(row['group'], tuple(row['path'])) for row in sample]
        assert len(cohort) == len(set(cohort)) == 256 and set(cohort) <= set(ordered)
        assert all(rungs[tuple(row['path'])] == CONFLICT_LEVELS.index(row['rung']) for row in sample)
        ordered = cohort
    remaining = [Cube(path, gid, began, round=rungs[path], origin=path) for gid, path in ordered]
    split_origins, solved_origins = set(), set()
    opened = {cube.path: cube for cube in remaining}
    certificate, joined_ending, verification = None, None, None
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
        pool = eager_pool(solver, packet) if variant == 'stock' else JointPool(solver, packet, full, variant)
        solver.set_phases(pool.formula.phases)
        joint_cnf = pool.formula.counts()
        initial = joint_cnf if variant == 'stock' else pool.crop_cnf
        assert initial == saved['initial_cnf']
        assert all(support(pool, row['letter'], row['site']) == row['literal']
                   for group in groups for row in group['split_variables'])
        phases['build'] = dict(awake_seconds=awake()-began, cpu_seconds=process_time()-cpu_began)
        values = ProjectedModel(FixedValues(solver))
        # The stock split ranks supplied crop letters, even with joined tails.
        split_pool = SimpleNamespace(case=SimpleNamespace(crib=packet['crib']),
                                     moves=pool.moves, n=pool.n)

        def snapshot(force=False):
            nonlocal last
            now = awake()
            if not force and now-last < 4:
                return
            last = now
            common = dict(status=state, stage=stage, elapsed_seconds=now-began, variant=variant,
                          cpu_seconds=process_time()-cpu_began, initial_cnf=initial, joint_cnf=joint_cnf,
                          installed_edges=getattr(pool, 'installed_edges', 0), sat=solver.accum_stats(),
                          active_letters=sum(map(len, packet['crib'])), phases=phases, levels=levels,
                          solved_cube=solved_cube, verified_at_awake=verification,
                          last_closure_seconds=last_closure-began, peak_rss_bytes=peak_rss())
            if sample is not None:
                pending = {cube.origin for cube in opened.values()}
                refuted = [path for _, path in ordered if path not in pending | solved_origins]
                publish(common | dict(sample_size=len(ordered), refuted_sample_paths=refuted,
                                      open_sample_leaves=len(pending), open_descendants=len(opened),
                                      sample_leaves_split=len(split_origins),
                                      split_operations=len(groups)-len(saved['groups']),
                                      solved_sample_leaves=len(solved_origins)))
                return
            by_depth, root = totals()
            result = dict(common, groups=groups, partition_depths=by_depth, root=root,
                         certificate=certificate, joined_ending=joined_ending,
                         closed_assignments=closed, witness_assignments=witnessed,
                         open_assignments=[record(cube.group, cube.path, 'open',
                                                  next_conflict_budget=CONFLICT_LEVELS[cube.round])
                                           for cube in opened.values()])
            if state != 'RUNNING':
                _, audited_root, audited_depths = audit(result)
                assert audited_root == root
                assert all(all(v == by_depth[d][k] for k, v in row.items())
                           for d, row in audited_depths.items())
            publish(result)

        def split(cube, plan, parent):
            path = cube.path
            start, cpu = awake(), process_time()
            leaves, pruned, probes = partition(solver, path, plan, guard)
            group = add_group(parent, path, plan, pruned, probes)
            group.update(partition_awake_seconds=awake()-start, partition_cpu_seconds=process_time()-cpu)
            closed.extend(record(group['id'], p, 'propagation') for p in pruned)
            del opened[path]
            split_origins.add(cube.origin)
            cubes = [Cube(p, group['id'], awake(), origin=cube.origin) for p in leaves]
            opened.update((cube.path, cube) for cube in cubes)
            return cubes

        try:
            last_closure = awake()
            for cube in remaining:
                cube.ready = last_closure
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
                    if found is True:
                        assert all(lit in values for lit in cube.path)
                    row['tried'] += 1
                    if found is True and variant != 'stock':
                        joined_ending = verify_candidate(pool, values, full)
                        if joined_ending is None:
                            row['incomplete_keys_blocked'] = row.get('incomplete_keys_blocked', 0)+1
                            found = None
                    if found is False:
                        row['refuted'] += 1
                        group['refuted'] += 1
                        group['refuted_prefixes'] += 1
                        del opened[cube.path]
                        closed.append(record(cube.group, cube.path, 'conflicts', round=index,
                                             budget=budget))
                    elif found is True:
                        candidate = key_projection(pool, values) | dict(plaintext=packet['crib'], sites=packet['sites'])
                        assert replay(packet, candidate, 'W4') == len(pool.case.crib)
                        guard()
                        certificate, verification, solved_cube = candidate, awake(), cube.path
                        row['solved'] += 1
                        group['solved'] += 1
                        solved_origins.add(cube.origin)
                        del opened[cube.path]
                        witnessed.append(record(cube.group, cube.path, 'witness'))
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
                        new_plan, consistent = child_lookahead(solver, split_pool, cube.path, guard)
                        group = groups[cube.group]
                        if not consistent:
                            group['refuted'] += 1
                            group['refuted_prefixes'] += 1
                            del opened[cube.path]
                            closed.append(record(cube.group, cube.path, 'lookahead', round=index,
                                                 budget=CONFLICT_LEVELS[-1]))
                            row = rows[group['depth'], CONFLICT_LEVELS[-1]]
                            row['lookahead_refuted'] = row.get('lookahead_refuted', 0)+1
                            last_closure = awake()
                            replacements[cube.path] = []
                        elif new_plan:
                            replacements[cube.path] = split(cube, new_plan, cube.group)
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
    output, deadline, packet, full, saved, variant, freeze = sys.argv[1:]
    output, packet, full, saved = map(Path, (output, packet, full, saved))
    freeze = None if freeze == '-' else Path(freeze)
    restrict_worker([packet, full, saved, freeze, output, output.with_suffix('.json.tmp')])
    sample = None if freeze is None else read(freeze)['pilot']['sample']
    search(read(packet), read(full) if variant != 'stock' else None, float(deadline),
           lambda row: write(output, row), read(saved), variant, sample)
