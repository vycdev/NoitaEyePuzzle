"""Check exact native continuation on a finite pigeonhole formula."""
from itertools import combinations, product
import sys

from cg1426_pool import NativeCounts
from ft1578_runtime import GIB, ROOT, read, write
from statecont_1838_native import Arena, KeptSolver
from statecont_1838_search import closed_mass

WORK = ROOT / 'generated/statecont_1838'


def mass_checks():
    patterns = [[], [[1]], [[1, 2], [2, 3]], [[3], [1, 3], [1, 2]], [[]]]
    placements = [{i for i, held in enumerate(bits, 1) if held}
                  for bits in product((False, True), repeat=4)]
    for cores in patterns:
        expected = sum(any(set(core) <= pins for core in cores) for pins in placements) / len(placements)
        assert closed_mass(cores, {1, 2, 3, 4}) == expected
    return len(patterns)


def observe(solver):
    return dict(stats=solver.accum_stats(), clauses=NativeCounts(solver.fixed_values).counts())


def advance(solver, count):
    results = []
    for _ in range(count):
        solver.conf_budget(64)
        status = solver.solve_limited()
        results.append(observe(solver) | {'status': status})
    return results


def main(mode, library, receipt):
    import sh1723_guarded_worker as guard

    guard.worker.ASSETS = WORK / 'assets'
    guard.check_limit(5 * GIB)
    nchecks = mass_checks()
    arena = Arena(library)
    state = WORK / 'tmp/context-checkpoint.bin'
    expected = WORK / 'tmp/context-expected.json'
    if mode == 'save':
        solver = KeptSolver(arena)
        positions = [[i * 8 + j + 1 for j in range(8)] for i in range(9)]
        for row in positions:
            solver.add_clause(row)
        for column in zip(*positions, strict=True):
            for a, b in combinations(column, 2):
                solver.add_clause([-a, -b])
        before = advance(solver, 3)[-1]
        assert before['stats']['conflicts'] >= 128
        arena.save(state, solver, None)
        write(expected, dict(before=before, after=advance(solver, 6)))
    elif mode == 'restore':
        (p, _), rebased = arena.load(state)
        solver = KeptSolver(arena, p)
        trace = read(expected)
        assert observe(solver) == {k: trace['before'][k] for k in ('stats', 'clauses')}
        assert advance(solver, 6) == trace['after']
        solver.delete()
        arena.clear()
        arena.load(state)
        write(receipt, dict(status='PASS', restart_trace_equal=True, rebased_words=rebased,
                            trace=trace, scope_union_oracle_cases=nchecks, memory_guard_bytes=5 * GIB))
    else:
        raise ValueError(mode)


if __name__ == '__main__':
    main(*sys.argv[1:])
