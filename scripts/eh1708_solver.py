"""Two bounded ways to choose which first-choice puzzle rows to release."""
from collections import Counter
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import signal
import sys
from time import process_time

from pysat.card import ITotalizer

from ch1704_solver import Puzzle, make_gates, with_deadline
from ds1484_packets import graph
from eh1708_inputs import native
from ft1578_runtime import awake, read, write
from rr1702_solver import BranchTimeout, check_certificate, timed_out, used_rows, variant
from sc1409_replay_sat import FALSE
from wt1694_solver import key_phases, limit_search_reads, solver_for, stock

SELECT_SECONDS = 2.0
SIZE_LIMIT = 6
BOUNDS = (3, 4, 5, 6)


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def row_mask(rows):
    return sum(1 << x for x in rows)


def minimal_cores(cores):
    kept = []
    for core in sorted(set(cores), key=lambda x: (x.bit_count(), x)):
        if not any(old & core == old for old in kept):
            kept.append(core)
    return kept


def route_cores(case, root, pulled, *, combine_both=False):
    """Prove contradictions by tracing fixed paths through the deck.

    Each mask records only fixed rows needed by its witness. Singleton arcs
    or inverse arcs from the unrestricted root need no row assumption.
    """
    n = case.n
    count, edges, observations = graph(case.packet())
    masks = root["root_domains"].copy()
    assert len(masks) == (case.a + count) * n
    parents = [None] * count
    for parent, child, x in edges:
        parents[child] = parent, x

    fixed = [x not in case.moves for x in range(case.a)]
    forces = [[mask == 1 << source for mask, source in
               zip(masks[x*n:(x+1)*n], row, strict=True)] for x, row in enumerate(pulled)]
    inverses = []
    inverse_forces = []
    conflicts = set()
    for x, row in enumerate(pulled):
        inverse = [0] * n
        choices = [0] * n
        for slot, source in enumerate(row):
            inverse[source] = slot
            options = masks[x*n+slot]
            if not options & (1 << source):
                conflicts.add((1 << x) if fixed[x] else 0)
            for old in bits(options):
                choices[old] += 1
        inverses.append(inverse)
        inverse_forces.append([c == 1 and bool(masks[x*n+inverse[old]] & (1 << old))
                               for old, c in enumerate(choices)])

    # Unrestricted root observations already pin the reader at each state.
    # A disagreement at any ancestor therefore also compares equalities
    # between observations from different messages at shared states.
    for state, slot, glyph in set(observations):
        offset = (case.a+state)*n
        glyph_bit = 1 << glyph
        masks[offset+slot] &= glyph_bit
        for other in range(n):
            if other != slot:
                masks[offset+other] &= ~glyph_bit
    if not all(masks):
        return [0]

    arrivals = [{} for _ in range(count)]
    for state, slot, glyph in observations:
        core = 0
        glyph_bit = 1 << glyph
        while True:
            if not masks[(case.a + state)*n + slot] & glyph_bit:
                conflicts.add(core)
            arrivals[state].setdefault((slot, glyph), set()).add(core)
            if state == 0:
                break
            state, x = parents[state]
            if fixed[x] and not forces[x][slot]:
                core |= 1 << x
            slot = pulled[x][slot]

    # Compare later restrictions with the same glyph routed forward from
    # each observation, including branches that share a prefix state.
    children = [[] for _ in range(count)]
    for parent, child, x in edges:
        children[parent].append((child, x))
    for state, slot, glyph in set(observations):
        pending = [(state, slot, 0)]
        glyph_bit = 1 << glyph
        while pending:
            at, pos, core = pending.pop()
            if not masks[(case.a+at)*n+pos] & glyph_bit:
                conflicts.add(core)
            if combine_both:
                arrivals[at].setdefault((pos, glyph), set()).add(core)
            for child, x in children[at]:
                depends = (1 << x) if fixed[x] and not inverse_forces[x][pos] else 0
                pending.append((child, inverses[x][pos], core | depends))

    # Multiple observations may reach one deck state without reading it
    # directly. Any two routes that violate its bijection give another core.
    for arrivals_at_state in arrivals:
        by_slot, by_glyph = {}, {}
        for (slot, glyph), group in arrivals_at_state.items():
            paths = minimal_cores(group)
            by_slot.setdefault(slot, []).append(paths)
            by_glyph.setdefault(glyph, []).append(paths)
        for groups in (by_slot, by_glyph):
            for alternatives in groups.values():
                for i, left in enumerate(alternatives):
                    for right in alternatives[i+1:]:
                        conflicts.update(a | b for a in left for b in right)
    return minimal_cores(conflicts)


def select(rows, cores, margins, tried, bound, deadline):
    """Prove the minimum over sizes, summed margins, then row tuple."""
    if 0 in cores:
        return "EMPTY", None
    order = sorted(rows, key=lambda x: (margins[x], x))
    cover = {x: sum(1 << i for i, core in enumerate(cores) if core & (1 << x))
             for x in order}
    all_cores = (1 << len(cores)) - 1
    suffix = [0] * (len(order) + 1)
    for i in range(len(order)-1, -1, -1):
        suffix[i] = suffix[i+1] | cover[order[i]]
    sums = [0]
    for x in order:
        sums.append(sums[-1] + margins[x])

    visits = 0
    best = None

    def visit(start, left, missed, weight, mask):
        nonlocal visits, best
        visits += 1
        if visits % 128 == 0 and awake() >= deadline:
            raise BranchTimeout
        if start + left > len(order) or missed & ~suffix[start]:
            return
        if best is not None and weight + sums[start+left] - sums[start] > best[0]:
            return
        if left == 0:
            if not missed and mask not in tried:
                candidate = weight, tuple(bits(mask)), mask
                if best is None or candidate < best:
                    best = candidate
            return
        for i in range(start, len(order)-left+1):
            x = order[i]
            visit(i+1, left-1, missed & ~cover[x], weight+margins[x], mask | (1 << x))

    try:
        for k in range(min(bound, len(order))+1):
            if awake() >= deadline:
                raise BranchTimeout
            visit(0, k, all_cores, 0, 0)
            if best is not None:
                return "HIT", best[2]
    except BranchTimeout:
        return "TIME_CAP", None
    return "EMPTY", None


class RowPuzzle(Puzzle):
    def __init__(self, stack, case, root, guess, deadline, native_root):
        super().__init__(stack, case, root, guess, deadline, native_root)
        self.full_text = all(None not in row for row in case.crib)
        self.releasable = tuple(used_rows(case)) if self.full_text else self.rows
        self.shared_build_attempted = True  # Arm B builds the shared formula.

    @contextmanager
    def limited(self, end):
        old = self.deadline
        self.deadline = min(old, end)
        try:
            yield
        finally:
            self.deadline = old


class BoundedFormula:
    """An incremental exact solve with one release literal for each row."""
    def __init__(self, stack, puzzle, cores, max_k, *, fixed_transport=False):
        self.puzzle = puzzle
        self.solver = solver = stack.enter_context(solver_for(variant(puzzle.case)))
        self.pool = pool = stock.build(solver, puzzle.case, puzzle.root, variant(puzzle.case))
        self.bounds = []
        self.gates = {}
        if pool.names is None:
            return
        self.gates = make_gates(pool, puzzle.rows, puzzle.guess["T"])
        if fixed_transport:
            self.add_fixed_transport()
        releases = []
        for row, gate in self.gates.items():
            if row not in puzzle.releasable:
                pool.formula.add(gate)
                continue
            # Match counting actual changes with choosing released rows.
            guessed_arcs = [pool.moves[row].inverse[new].get((old+1) % pool.n, FALSE)
                            for new, old in enumerate(puzzle.guess["T"][row])]
            pool.formula.add(gate, *(-arc for arc in guessed_arcs))
            releases.append(-gate)
        for core in cores:
            pool.formula.add(*(-self.gates[x] for x in bits(core)))
        if releases:
            with ITotalizer(lits=releases, ubound=max_k, top_id=pool.formula.variables) as total:
                pool.formula.variables = total.top_id
                for clause in total.cnf.clauses:
                    pool.formula.raw(clause)
                self.bounds = total.rhs[:]
        solver.set_phases(key_phases(pool, puzzle.guess))

    def add_fixed_transport(self):
        """Materialize the deferred high bits of routes already fixed by a gate."""
        pool = self.pool
        if not hasattr(pool, "deferred_copies"):
            return
        guards = {pool.moves[x]: (gate, self.puzzle.guess["T"][x])
                  for x, gate in self.gates.items()}
        width = pool.eager_width
        with pool.formula.section("eh1708_fixed_transport"):
            for copy in pool.deferred_copies:
                if copy.known_move not in guards:
                    continue
                gate, first = guards[copy.known_move]
                for new, old in enumerate(first):
                    if new == old:
                        continue
                    for left, right in zip(copy.before[old][width:], copy.after[new][width:], strict=True):
                        pool.formula.equality(gate, left, right)

    def assumptions(self, k):
        return [-self.bounds[k]] if k < len(self.bounds) else []

    def solve(self, k, end):
        if self.pool.names is None:
            return "HARD_UNSAT", None
        assumptions = self.assumptions(k)
        while awake() < end:
            self.solver.conf_budget(240)
            self.solver.dec_budget(max(12_000, 2 * self.pool.formula.variables))
            verdict = self.solver.solve_limited(assumptions=assumptions)
            if verdict is False:
                return "UNSAT", None
            if verdict is True:
                return "SAT", stock.extract(self.pool, self.solver, "eager")[0]
        return "TIME_CAP", None


def certify(puzzle, key, released):
    return check_certificate(puzzle.case, key, [[r] for r in puzzle.guess["T"]], set(released), 1)


def decide(puzzle, margins, config, report, seed=()):
    usable = row_mask(puzzle.releasable)
    diverse = config.get("core_order") == "diverse"
    traced = route_cores(puzzle.case, puzzle.root, puzzle.pulled, combine_both=diverse)
    cores = minimal_cores(c & usable for c in [*seed, *traced])
    known = set(cores)
    tried, unresolved = set(), set()
    lower = 0
    bound = config["size_bound"]
    counts = Counter()

    def update_bound(end):
        nonlocal lower
        status, hit = select(puzzle.releasable, cores, margins, (), bound,
                             min(end, awake() + SELECT_SECONDS))
        if status == "HIT":
            lower = max(lower, hit.bit_count())
        elif status == "EMPTY":
            lower = max(lower, bound+1)
        return status

    def finish(status, key=None, branch=None):
        if lower <= bound and awake() < puzzle.deadline:
            update_bound(puzzle.deadline)
        return dict(status=status, lower_bound=lower, hard_contradiction=0 in cores,
                    known_cores=len(known), final_cores=[list(bits(c)) for c in cores],
                    unresolved=[list(bits(x)) for x in sorted(unresolved)],
                    sizes_tried=dict(counts), certificate=key, certificate_branch=branch)

    report(dict(arm="seed", cores=[list(bits(c)) for c in cores]))
    if 0 in cores:
        return finish("HARD_UNSAT")
    if update_bound(puzzle.deadline) == "EMPTY":
        return finish("PROVED_ABOVE_BOUND")
    start = awake()
    for arm, offset in config["schedule"]:
        end = min(puzzle.deadline, start+offset)
        if awake() >= end:
            continue
        if arm == "A":
            while awake() < end:
                select_start = awake()
                status = update_bound(end)
                if status == "EMPTY":
                    return finish("PROVED_ABOVE_BOUND")
                status, hit = select(puzzle.releasable, cores, margins, tried, bound,
                                     min(end, awake()+SELECT_SECONDS))
                select_time = awake()-select_start
                if status != "HIT":
                    report(dict(arm="A", status=status, selector_seconds=select_time, lower_bound=lower))
                    break
                tried.add(hit)
                freed = frozenset(bits(hit))
                counts[f"A:{len(freed)}"] += 1
                active = puzzle.all_rows - freed
                repair_start = awake()
                with puzzle.limited(min(end, awake()+config["repair_seconds"])):
                    verdict, key, raw, method = puzzle.query(active, 0)
                entry = dict(arm="A", status=verdict, released=sorted(freed), lower_bound=lower,
                             selector_seconds=select_time, repair_seconds=awake()-repair_start,
                             method=method)
                if verdict == "UNSAT":
                    minimize = awake()
                    # Unused rows cannot affect supplied full-text constraints.
                    # Keep a contradiction that uses them if their removal was
                    # not itself checked.
                    priorities = margins
                    if diverse:
                        # Remove rows already well represented in observed cores
                        # first. Only a replayed contradiction can drop a row.
                        priorities = {
                            x: (sum(bool(mask & (1 << x)) for mask in cores), margin)
                            for x, margin in margins.items()
                        }
                        wide = max(margins.values(), default=0) + 1
                        priorities = {x: frequency * wide + margin
                                      for x, (frequency, margin) in priorities.items()}
                    with puzzle.limited(end):
                        core, checks = puzzle.minimize(frozenset(raw), priorities, method)
                        # Full-text unused moves can be replaced by the legal
                        # first-choice row without changing any observation.
                        core = core & set(puzzle.releasable)
                    mask = row_mask(core)
                    assert not mask & hit and mask not in cores
                    known.add(mask)
                    cores = minimal_cores([*cores, mask])
                    unresolved = {old for old in unresolved if old & mask}
                    entry.update(core=sorted(core), minimization_checks=checks,
                                 minimization_seconds=awake()-minimize)
                if verdict == "TIME_CAP":
                    unresolved.add(hit)
                if verdict == "SAT":
                    entry["independent"] = certify(puzzle, key, freed)
                report(entry)
                if verdict == "SAT":
                    return finish("CERTIFIED", key, entry)
                if 0 in cores:
                    return finish("HARD_UNSAT")
        elif arm == "B":
            with ExitStack() as stack:
                setup = awake()
                try:
                    formula = with_deadline(min(end, setup+config["build_seconds"]),
                                            lambda: BoundedFormula(
                                                stack, puzzle, sorted(known), bound,
                                                fixed_transport=config.get("fixed_transport", False),
                                            ))
                except BranchTimeout:
                    report(dict(arm="B", status="BUILD_CAP", seconds=awake()-setup))
                    continue
                report(dict(arm="B", status="BUILT", seconds=awake()-setup,
                            cnf=formula.pool.formula.counts()))
                active_bounds = [k for k in BOUNDS if lower <= k <= bound]
                for i, k in enumerate(active_bounds):
                    if awake() >= end:
                        break
                    counts[f"B:{k}"] += 1
                    now = awake()
                    until = now + (end-now)/(len(active_bounds)-i)
                    verdict, key = formula.solve(k, until)
                    entry = dict(arm="B", status=verdict, bound=k, seconds=awake()-now)
                    if verdict == "HARD_UNSAT":
                        report(entry)
                        return finish("HARD_UNSAT")
                    if verdict == "UNSAT":
                        lower = max(lower, k+1)
                    if verdict == "SAT":
                        released = [x for x in puzzle.rows if key["T"][x] != puzzle.guess["T"][x]]
                        assert len(released) <= k
                        entry.update(released=released, independent=certify(puzzle, key, released))
                    entry["lower_bound"] = lower
                    report(entry)
                    if verdict == "SAT":
                        return finish("CERTIFIED", key, entry)
                    if lower > bound:
                        return finish("PROVED_ABOVE_BOUND")
        else:
            raise ValueError(arm)
    return finish("TIME_CAP")


def run(packet, root, first, config, output, journal, seed_path, parent, deadline):
    solver_native = native(output.with_suffix(".native"))
    paths = [packet, root, first, config, output, output.with_suffix(".json.tmp"), journal, *solver_native.files]
    if seed_path is not None:
        paths.append(seed_path)
    limit_search_reads(paths)
    assert os.getppid() == parent
    signal.signal(signal.SIGALRM, timed_out)
    clock, cpu = awake(), process_time()
    case, restrictions, proposal = stock.load_case(packet), read(root), read(first)
    settings = read(config)
    seed = []
    if seed_path is not None and seed_path.exists():
        with seed_path.open() as stream:
            seed = [row_mask(json.loads(line)["core"]) for line in stream]

    with ExitStack() as stack, journal.open("x") as events:
        puzzle = RowPuzzle(stack, case, restrictions, proposal["guess"], deadline, solver_native)

        def report(entry):
            assert os.getppid() == parent
            events.write(json.dumps(dict(entry, awake_seconds=awake()-clock), sort_keys=True) + "\n")
            events.flush()

        result = decide(puzzle, dict(enumerate(proposal["margins"])), settings, report, seed)
        if result["certificate_branch"] is not None:
            result["certificate_seconds"] = awake()-clock
        write(output, dict(result, awake_seconds=awake()-clock, cpu_seconds=process_time()-cpu,
                           counts=dict(puzzle.counts), rows=list(puzzle.releasable)))


if __name__ == "__main__":
    packet, root, first, config, output, journal, seed, parent, deadline = sys.argv[1:]
    run(*map(Path, (packet, root, first, config, output, journal)),
        None if seed == "-" else Path(seed), int(parent), float(deadline))
