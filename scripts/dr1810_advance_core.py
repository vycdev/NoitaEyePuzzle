"""Position-only contradiction certificates for the widened pure-advance bank."""

from collections import Counter
from itertools import combinations
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

from dr1810_drift import BudgetReached, load_solver, mask_of, rotate, solve_limited
from dr1810_sat import advance_groups, bank_clauses, position


def lower_bound(groups, k, n):
    """Any <=k observations are possible with a bank admitting adjacency."""
    if len(groups) != 1:
        return k + 1
    by_phase = Counter(t for phases in groups[0].values() for t in phases)
    sizes = [len(phases) for phases in groups[0].values()]
    # At k+1 observations one needs all reads to be distinct for every
    # placement. A cross-glyph/phase pair can always share a reader.
    if max(*sizes, *by_phase.values(), 0) >= k + 1:
        return k + 1
    m = k + 2
    # A matching of 3 glyphs to distinct phases aligns three reads. By
    # Konig's theorem a size-m obstruction with no such matching would
    # be coverable by at most 2 glyph/phase vertices.
    if sum(sorted(by_phase.values(), reverse=True)[:2]) >= m:
        return m
    # A glyph and a phase cannot obstruct: after placing the large glyph,
    # put the other same-phase glyphs into separate occupied bank sites
    # whenever possible, requiring at most max(a,b+1) sites.
    if max(by_phase.values(), default=0) + 1 > k:
        return m
    sizes.sort(reverse=True)
    if len(sizes) >= 2:
        for a in range(max(1, m - sizes[1]), min(sizes[0], m - 1) + 1):
            b = m - a
            # Average overlap of the two patterns over nonzero shifts.
            if a * b - min(a, b) <= (n - 1) * (m - k - 1):
                return m
    return m + 1


def pair_infeasible(a, b, n, k, injective):
    minimum_overlap = a.bit_count() + b.bit_count() - k
    if minimum_overlap <= 0:
        return False
    return all((a & rotate(b, d, n)).bit_count() < minimum_overlap
               for d in range(int(injective), n))


def pair_certificate(groups, n, k, deadline):
    rows = sorted(((len(phases), scope, glyph, phases) for scope, row in enumerate(groups)
                   for glyph, phases in row.items()), key=lambda item: (-item[0], item[1], item[2]))
    best = None
    for (a_count, first, _, a), (b_count, last, _, b) in combinations(rows, 2):
        if process_time() >= deadline:
            break
        if a_count + b_count <= k:
            continue
        left = mask_of((-t) % n for t in a)
        right = mask_of((-t) % n for t in b)
        injective = first == last
        if not pair_infeasible(left, right, n, k, injective):
            continue
        chosen = [list(a), list(b)]
        for side, phase in [(0, t) for t in a] + [(1, t) for t in b]:
            bit = 1 << ((-phase) % n)
            x, y = (left ^ bit, right) if side == 0 else (left, right ^ bit)
            if pair_infeasible(x, y, n, k, injective):
                left, right = x, y
                chosen[side].remove(phase)
        positions = sorted([a[t] for t in chosen[0]] + [b[t] for t in chosen[1]])
        if best is None or (len(positions), positions) < (len(best), best):
            best = positions
    return best


def selectable_formula(groups, n, k, deadline):
    bank, allocated, clauses = bank_clauses(n, k, adjacent=True)
    anchor = max(((scope, glyph) for scope, values in enumerate(groups) for glyph in values),
                 key=lambda x: len(groups[x[0]][x[1]]))
    selectors = {}
    for scope, row in enumerate(groups):
        occupied = [[] for _ in range(n)]
        for glyph, phases in row.items():
            if process_time() >= deadline:
                raise BudgetReached
            requirements = {}
            for t, loc in phases.items():
                allocated += 1
                requirements[t] = allocated
                selectors[allocated] = loc
            one_placement = []
            for start in (0,) if (scope, glyph) == anchor else range(n):
                allocated += 1
                one_placement.append(allocated)
                occupied[start].append(allocated)
                clauses.extend([-allocated, -guard, bank[(start - t) % n]]
                               for t, guard in requirements.items())
            clauses.append(one_placement)
        for lits in occupied:
            if len(lits) > 1:
                enc = CardEnc.atmost(lits, bound=1, top_id=allocated, encoding=EncType.seqcounter)
                clauses.extend(enc.clauses)
                allocated = enc.nv
    return clauses, selectors


def minimum_master(size, rows, target, k, corrections, deadline):
    """Every smaller contradiction must hit each certified correction set."""
    variables = list(range(1, size + 1))
    choice = CardEnc.equals(variables, bound=target, encoding=EncType.seqcounter)
    clauses = list(choice.clauses)
    allocated = choice.nv
    cover = {}
    for i, (glyph, phase) in enumerate(rows, 1):
        ids = []
        for vertex in (("glyph", glyph), ("phase", phase)):
            if vertex not in cover:
                allocated += 1
                cover[vertex] = allocated
            ids.append(cover[vertex])
        clauses.append([-i, *ids])
    # Matching more than target-k edges would align enough observations
    # onto one site to give a constructive satisfying bank.
    limit = CardEnc.atmost(list(cover.values()), bound=target - k,
                           top_id=allocated, encoding=EncType.seqcounter)
    clauses.extend(limit.clauses)
    clauses.extend(corrections)
    solver = Cadical195()
    try:
        load_solver(solver, clauses, deadline)
    except BudgetReached:
        solver.delete()
        raise
    return solver


def grow_satisfiable(solver, active, positions, deadline):
    selected = set(active)
    available = [i for i in range(len(positions)) if i not in selected]
    stack = [available]
    while stack and process_time() < deadline:
        block = stack.pop()
        if not block:
            continue
        trial = [positions[i] for i in [*selected, *block]]
        try:
            sat = solve_limited(solver, min(deadline, process_time() + .10), trial)
        except BudgetReached:
            sat = False
        if sat:
            selected.update(block)
        elif len(block) > 1:
            half = len(block) // 2
            stack.extend([block[half:], block[:half]])
    return [i + 1 for i in range(len(positions)) if i not in selected]


def global_minimum(solver, selectors, kinds, k, lower, best, deadline):
    by_loc = {loc: s for s, loc in selectors.items()}
    ordered = sorted(selectors)
    rows = [kinds[selectors[s]] for s in ordered]
    corrections = []
    proved_lower = lower
    # The phase-bank solver only returns a verdict. The master model
    # chooses positions for a contradiction and has no deck variables.
    for target in range(lower, len(best)):
        try:
            with minimum_master(len(ordered), rows, target, k, corrections, deadline) as master:
                while solve_limited(master, deadline):
                    chosen = [v - 1 for v in master.get_model() if 1 <= v <= len(ordered)]
                    trial = [ordered[i] for i in chosen]
                    if not solve_limited(solver, deadline, trial):
                        core = sorted(selectors[s] for s in solver.get_core())
                        assert len(core) == target
                        return core, target
                    correction = grow_satisfiable(solver, chosen, ordered,
                                                  min(deadline, process_time() + .40))
                    assert correction
                    corrections.append(correction)
                    master.add_clause(correction)
                proved_lower = target + 1
        except BudgetReached:
            break
    assert all(p in by_loc for p in best)
    return best, proved_lower


def certificate(cipher, tier, n, k, cpu_cap):
    start = process_time()
    deadline = start + cpu_cap
    groups = advance_groups(cipher, tier, n)
    lower = lower_bound(groups, k, n)
    direct = [sorted(row.values())[:k + 1] for values in groups for row in values.values()
              if len(row) > k]
    if direct:
        best = min(direct)
        method = "one glyph exceeds bank capacity"
    else:
        best = pair_certificate(groups, n, k, start + min(.50, cpu_cap / 3))
        method = "two translated phase patterns exceed bank capacity"
    if best is None or len(best) > lower:
        try:
            shrink_deadline = start + min(25.0, cpu_cap / 2)
            clauses, selectors = selectable_formula(groups, n, k, deadline)
            with Cadical195() as solver:
                load_solver(solver, clauses, deadline)
                by_position = {loc: s for s, loc in selectors.items()}
                active = list(selectors) if best is None else [by_position[p] for p in best]
                if solve_limited(solver, shrink_deadline, active):
                    raise AssertionError("Reported contradiction has a satisfying bank")
                assert solver.get_core()
                active = sorted(solver.get_core())
                candidate = sorted(selectors[s] for s in active)
                if best is None or len(candidate) <= len(best):
                    best, method = candidate, "joint phase and bank SAT proof"
                # Resume from the certified core if an individual probe
                # times out. Every accepted deletion is an exact proof.
                for var in active.copy():
                    if len(best) == lower or process_time() >= shrink_deadline:
                        break
                    trial = [s for s in active if s != var]
                    try:
                        sat = solve_limited(solver, min(shrink_deadline, process_time() + .40), trial)
                    except BudgetReached:
                        continue
                    if not sat:
                        active = sorted(solver.get_core())
                        assert active
                        candidate = sorted(selectors[s] for s in active)
                        if len(candidate) <= len(best):
                            best, method = candidate, "joint phase and bank SAT proof"
                if tier == "B" and len(best) > lower and process_time() < deadline:
                    kinds = {where: (glyph, phase) for glyph, phases in groups[0].items()
                             for phase, where in phases.items()}
                    optimized, lower = global_minimum(solver, selectors, kinds, k, lower, best, deadline)
                    if len(optimized) < len(best):
                        best, method = optimized, "minimum joint phase and bank SAT proof"
        except BudgetReached:
            pass
    if best is None:
        # Full input is the already proved certificate if extraction caps.
        best = sorted(p for row in groups for phases in row.values() for p in phases.values())
        method = "full joint phase and bank SAT proof"
    assert len(best) >= lower
    return dict(kind=method, positions=[position(*p, len(cipher)) for p in best],
                certified_global_lower_bound=lower,
                global_minimum_proven=len(best) == lower,
                cpu_seconds=round(process_time() - start, 6))
