"""Run one footprint-limited synthetic reader or exact next-letter probe."""
from time import process_time
import sys

from ft1578_runtime import ROOT, awake, read, write

WORK = ROOT / 'generated/langsearch_1832'
BRIDGE = WORK / 'assets/deadline.dylib'


def next_rows(data, end, stop, query_slice):
    """Check candidate emissions against the reader's exact connected prefix."""
    from cg1426_pool import MeteredFormula
    from cw1656_worker import timed_solver
    from fs1811_repair import CardPaths, prefix, solve
    from fs1813_conflicts import connect_returns, set_phases
    from sp1788_paths import observations
    from wt1694_solver import solver_for

    packet = data['packet']
    supplied = prefix(packet)
    sample = observations(supplied)

    def root(paths, message, t, letter):
        history = supplied['crib'][message][:t]
        hops = tuple((x, i+1, -1) for i, x in reversed(list(enumerate(history))) if x)
        return paths.walk(letter, t, hops)

    with solver_for('stock') as solver, timed_solver(solver, BRIDGE) as (timer, _):
        formula = MeteredFormula(solver)
        paths = CardPaths(formula, packet, data['menus'])
        paths.seed(supplied, sample, data['rule']['max_equal_moves'])
        connect_returns(paths, supplied, sample)
        hint = data['proposal']
        set_phases(solver, paths.pool, hint)
        glyph_roots = {}
        # The same shortest-clock representatives as the frozen reader.
        for m, t, letter, glyph in sorted(sample, key=lambda obs: (obs[1], obs)):
            if glyph not in glyph_roots:
                glyph_roots[glyph] = root(paths, m, t, letter)
        for position, glyph in packet['names']:
            glyph_roots[glyph] = paths.pool.constant_endpoint(position).bits
        for m, body in enumerate(supplied['crib']):
            t = len(body)
            if t == len(packet['crib'][m]):
                continue
            glyph = packet['ciphertext'][m][t]
            row = []
            for letter in range(packet['a']):
                if process_time() >= stop or awake() >= end:
                    row.append(None)
                    continue
                emission = root(paths, m, t, letter)
                if glyph in glyph_roots:
                    assumptions = [paths.matches(emission, glyph_roots[glyph])]
                else:
                    assumptions = [-paths.matches(emission, other) for other in glyph_roots.values()]
                if -1 in assumptions:
                    row.append(False)
                else:
                    row.append(solve(solver, timer, [lit for lit in assumptions if lit != 1],
                                     end, min(stop, process_time()+query_slice)))
            yield dict(message=m, position=t, glyph=glyph, exact_verdicts=row,
                       formula=formula.counts())


def ranks(data, output, end, budget):
    rows = []
    started = process_time()
    for row in next_rows(data, end, started+budget, 0.38):
        rows.append(row)
        write(output, dict(status='RUNNING', rows=rows))
    write(output, dict(status='COMPLETE', rows=rows, process_cpu_seconds=process_time()-started))


def main(limit, phase, source, output, end, budget):
    import sh1723_guarded_worker as guard

    guard.worker.ASSETS = WORK / 'assets'
    guard.check_limit(int(limit))
    data = read(source)
    if phase == 'supply':
        from fs1817_reader import search
        search(data, output, float(end), float(budget), BRIDGE)
    elif phase == 'ranks':
        ranks(data, output, float(end), float(budget))
    else:
        raise ValueError(phase)


if __name__ == '__main__':
    main(*sys.argv[1:])
