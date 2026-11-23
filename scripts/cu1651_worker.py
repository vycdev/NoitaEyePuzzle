"""Partition the eager W4 practice crop by each letter's displaced sites."""
from collections import Counter
import ctypes
from pathlib import Path
import sys
from time import process_time

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, read, replay, write
from ls1649_prefix import FrontierPool
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_prefix import key_projection, restrict_worker

DEPTH = 10
TOP_LETTERS = 4
PER_LETTER = 3
CONFLICT_LEVELS = (8, 32, 128, 512, 2048)


def eager_pool(solver, packet):
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ('names', 'moves')}))
    assert all(body and None not in body for body in case.crib)
    pool = FrontierPool(solver, case, list(map(len, case.crib))).pool
    assert not pool.deferred_copies
    return pool


def support(pool, letter, site):
    """A site moves iff its inverse row omits the advance-only arc."""
    return -pool.moves[letter].inverse[site].get((site + 1) % pool.n, FALSE)


def lookahead(solver, pool):
    frequency = Counter(x for body in pool.case.crib for x in body)
    letters = sorted(frequency, key=lambda x: (-frequency[x], x))[:TOP_LETTERS]
    viable, forced = [], 0
    for x in letters:
        for site in range(pool.n):
            lit = support(pool, x, site)
            if abs(lit) == TRUE:
                continue
            plus, implied_plus = solver.propagate(assumptions=[lit])
            minus, implied_minus = solver.propagate(assumptions=[-lit])
            if not (plus and minus) or not implied_plus or not implied_minus:
                # A root-assigned assumption can succeed without a trail.
                forced += 1
                continue
            gain = len(implied_plus), len(implied_minus)
            viable.append(dict(letter=x, site=site, literal=lit, propagated=gain,
                               score=(1+gain[0])*(1+gain[1])))
    counts = Counter()
    chosen = []
    for row in sorted(viable, key=lambda r: (-r['score'], -frequency[r['letter']], r['letter'], r['site'])):
        x = row['letter']
        if counts[x] < PER_LETTER:
            counts[x] += 1
            chosen.append(row)
            if len(chosen) == DEPTH:
                break
    return chosen, dict(known_counts={x: frequency[x] for x in letters},
                        scored=len(viable), forced=forced)


def up_filter(solver, splits, progress=lambda: None):
    """Visit stationary-first binary prefixes. Each rejected prefix covers one disjoint subtree."""
    survivors, rejected = [], []
    tested = 0

    def visit(prefix):
        nonlocal tested
        tested += 1
        ok, _ = solver.propagate(assumptions=list(prefix))
        if not ok:
            rejected.append(prefix)
        elif len(prefix) == len(splits):
            survivors.append(prefix)
        else:
            lit = splits[len(prefix)]
            visit(prefix + (-lit,))
            visit(prefix + (lit,))
        progress()

    visit(())
    assert len(survivors) + covered(len(splits), rejected) == 1 << len(splits)
    return survivors, rejected, tested


def covered(depth, prefixes):
    return sum(1 << (depth - len(p)) for p in prefixes)


def bounded(solver, pool, cube, conflicts):
    solver.conf_budget(conflicts)
    solver.dec_budget(max(12_000, 2 * pool.formula.variables))
    return solver.solve_limited(assumptions=list(cube))


def search(packet, stop, publish):
    began, cpu_began = awake(), process_time()
    status, stage = 'RUNNING', 'build'
    plan, look = [], {}
    certificate, verification = None, None
    depth, total = None, None
    closed, solved = [], []
    levels = []
    last = 0
    phases = {}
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
            if not force and now - last < 4:
                return
            last = now
            refuted = sum(r['leaf_count'] for r in closed)
            publish(dict(status=status, stage=stage, elapsed_seconds=now-began,
                         cpu_seconds=process_time()-cpu_began, initial_cnf=initial,
                         sat=solver.accum_stats(), active_by_body=list(map(len, pool.case.crib)),
                         active_letters=sum(map(len, pool.case.crib)), split_variables=plan,
                         lookahead=look, depth=depth, full_cube_count=total, phases=phases,
                         levels=levels, refuted=refuted, refuted_prefixes=len(closed),
                         solved=len(solved), open=total-refuted-len(solved) if total is not None else None,
                         solved_cube=solved[0] if solved else None, verified_at_awake=verification,
                         peak_rss_bytes=peak_rss(), certificate=certificate))

        def expired():
            return awake() >= stop-.4

        def persist():
            snapshot(True)

        stage = 'lookahead'
        persist()
        phase_awake, phase_cpu = awake(), process_time()
        if solver.propagate()[0]:
            plan, look = lookahead(solver, pool)
        splits = tuple(row['literal'] for row in plan)
        depth, total = len(splits), 1 << len(splits)
        phases['lookahead'] = dict(awake_seconds=awake()-phase_awake, cpu_seconds=process_time()-phase_cpu)
        look['fixed_at_awake'] = awake()
        # Publish the fixed variables and stationary-first order before cubing and SAT dispatch.
        stage = 'unit_propagation'
        persist()
        phase_awake, phase_cpu = awake(), process_time()
        survivors, pruned, tested = up_filter(solver, splits)
        for cube in pruned:
            closed.append(dict(leaf_count=1 << (depth-len(cube))))
        phases['unit_propagation'] = dict(awake_seconds=awake()-phase_awake,
            cpu_seconds=process_time()-phase_cpu, tested_prefixes=tested, refuted_prefixes=len(pruned),
            refuted_leaves=covered(depth, pruned), survivors=len(survivors),
            refuted_share=covered(depth, pruned)/total, sat=solver.accum_stats())
        stage = 'short_conflict_filter'
        persist()
        round_index = 0
        while survivors and not solved and not expired():
            budget = CONFLICT_LEVELS[min(round_index, len(CONFLICT_LEVELS)-1)]
            row = dict(round=round_index+1, conflict_budget=budget, entering=len(survivors), tried=0,
                       refuted=0, refuted_share_attempted=None, solved=0, deferred=0,
                       cpu_seconds=0., awake_seconds=0., conflicts=0)
            levels.append(row)
            phase_awake, phase_cpu = awake(), process_time()
            before = solver.accum_stats()['conflicts']
            next_round = []
            for cube in survivors:
                if expired():
                    break
                found = bounded(solver, pool, cube, budget)
                row['tried'] += 1
                if found is False:
                    row['refuted'] += 1
                    closed.append(dict(leaf_count=1))
                elif found is True:
                    key = key_projection(pool, values)
                    assert all((lit in values) for lit in cube)
                    certificate = key | dict(plaintext=packet['crib'], sites=packet['sites'])
                    assert replay(packet, certificate, 'W4') == len(pool.case.crib)
                    verification = awake()
                    solved.append(cube)
                    row['solved'] += 1
                else:
                    next_round.append(cube)
                    row['deferred'] += 1
                row.update(cpu_seconds=process_time()-phase_cpu, awake_seconds=awake()-phase_awake,
                           conflicts=solver.accum_stats()['conflicts']-before,
                           refuted_share_attempted=row['refuted']/row['tried'])
                snapshot()
                if solved:
                    break
            if solved or expired():
                break
            assert row['tried'] == row['entering']
            survivors = next_round
            round_index += 1
            stage = 'conquer'
            persist()
        status = 'SAT' if solved else 'TIME_CAP' if survivors else 'UNSAT'
        persist()


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, packet = sys.argv[1:]
    output, packet = map(Path, (out, packet))
    restrict_worker([packet, output, output.with_suffix('.json.tmp')])
    search(read(packet), float(stop), lambda row: write(output, row))
