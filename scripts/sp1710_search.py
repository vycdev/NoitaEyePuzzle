"""Exact whole-message proof by incremental prefix search and physical replay."""
from collections import Counter
from contextlib import ExitStack
import os
from pathlib import Path
import signal

from cg1426_pool import MeteredFormula, ProjectedModel
from ch1704_native import NativeRoot
from ch1704_solver import make_gates, minimum_hit, with_deadline
from cw1656_worker import timed_solver
from dc1483_lean import compact_layout
from eh1708_solver import RowPuzzle, bits, minimal_cores, route_cores
from fm1577_worker import limit_reads
from ft1578_runtime import awake, read, write
from rr1702_solver import BranchTimeout, check_certificate, timed_out
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues
from wt1694_solver import Cuts, LEVELS, key_phases, limit_search_reads, relax_core, solver_for, stock
from w4r1482_paths import add_prefix_paths
from pysat.card import ITotalizer

ROW_BOUND = 6
BRANCH_CAP = 34
BRANCH_PHASE = 1350
SHUFFLE_RADIUS_SECONDS = 95
SHUFFLE_RADIUS_LEVELS = (0, 1, 2, 3, 4, 6)
SHUFFLE_RANKED_SECONDS = 65
TIMER_RESERVE = 1.5


def checked(case, key):
    return check_certificate(case, key, [[row] for row in key["T"]], set(), 1)


class PrefixReplay:
    """Materialize just enough suffix constraints to refute each proposed key."""

    def __init__(self, solver, case, root, guess, *, match=False):
        self.solver = solver
        kind, args, _, _, _ = compact_layout("adaptive", case, root)
        pool = self.pool = kind(MeteredFormula(solver), case, root, *args)
        self.calls = 0
        self.models = 0
        self.failures = Counter()
        self.depths = [[] for _ in case.crib]
        self.gates = {}
        self.bounds = []
        if pool.names is None:
            return
        pool.prepare("B")
        add_prefix_paths(pool, root)
        self.values = ProjectedModel(FixedValues(solver))
        solver.set_phases(key_phases(pool, guess))
        if match:
            rows = [x for x in range(case.a) if x not in case.moves]
            self.gates = make_gates(pool, rows, guess["T"])
            for x, gate in self.gates.items():
                arcs = [pool.moves[x].inverse[new].get((old + 1) % pool.n, FALSE)
                        for new, old in enumerate(guess["T"][x])]
                pool.formula.add(gate, *(-arc for arc in arcs))
            if self.gates:
                with ITotalizer(lits=[-gate for gate in self.gates.values()], ubound=ROW_BOUND,
                                top_id=pool.formula.variables) as total:
                    self.bounds = total.rhs[:]
                    pool.formula.variables = total.top_id
                    for clause in total.cnf.clauses:
                        pool.formula.raw(clause)

    def at_most(self, k):
        return [-self.bounds[k]] if k < len(self.bounds) else []

    def hard_core(self, core):
        self.pool.formula.add(*(-self.gates[x] for x in sorted(core)))

    def test(self, active, end, timer, *, snapshot=lambda: None):
        if self.pool.names is None:
            return "UNSAT", None, []
        deadline, hit = timer
        while awake() < end:
            deadline(end)
            self.solver.conf_budget(450)
            self.solver.dec_budget(max(12000, 2 * self.pool.formula.variables))
            result = self.solver.solve_limited(assumptions=list(active))
            self.calls += 1
            if hit():
                break
            if result is False:
                return "UNSAT", None, list(self.solver.get_core() or [])
            if result is True:
                self.models += 1
                key, pushes = self.pool.candidate(self.values)
                text, failures = self.pool.trace(key, pushes, self.values)
                if not failures:
                    key["plaintext"] = text
                    checked(self.pool.case, key)
                    return "SAT", key, None
                for path, index, partial, glyph in failures:
                    self.pool.extend(path, index + 1)
                    size = self.pool.explain(key, pushes, path, index, partial, glyph)
                    self.failures[size] += 1
                    self.depths[self.pool.paths.index(path)].append(index)
            snapshot()
        return "TIME_CAP", None, None

    def stats(self):
        return dict(calls=self.calls, candidate_keys=self.models, cnf=self.pool.formula.counts(),
                    rejected_suffix_paths=sum(self.failures.values()),
                    failed_path_clause_sizes=dict(self.failures),
                    failed_positions=[sorted(set(row)) for row in self.depths],
                    sat=self.solver.accum_stats())


def hidden_route_cores(case, root, pulled):
    """Follow anchored glyphs until the first hidden read that cannot occur.

    A route depends only on guessed rows for arcs with more than one possible
    successor. A hidden letter adds the dependencies that force its reader.
    Reset names contribute only where the unrestricted root fixes their slot.
    """
    n = case.n
    domains = root["root_domains"]
    push = [[row.index(old) for old in range(n)] for row in pulled]
    unique = [[bool(domains[x*n+push[x][old]] & (1 << old))
               and sum(bool(domains[x*n+new] & (1 << old)) for new in range(n)) == 1
               for old in range(n)] for x in range(case.a)]
    initial = {}
    for slot, mask in enumerate(domains[case.a*n:(case.a+1)*n]):
        if mask.bit_count() == 1:
            initial[mask.bit_length()-1] = slot, 0
    readers = {site: x for x, site in enumerate(case.readers)}
    cores = []
    for crib, body in zip(case.crib, case.ciphertext, strict=True):
        at = initial.copy()
        for known, glyph in zip(crib, body, strict=True):
            if known is None:
                if glyph not in at:
                    break
                site, depends = at[glyph]
                x = readers.get(site)
                if x is None:
                    cores.append(depends)
                    break
            else:
                x, depends = known, 0
                at[glyph] = case.readers[x], 0
            at = {g: (push[x][site], trace | depends |
                       (0 if x in case.moves or unique[x][site] else 1 << x))
                  for g, (site, trace) in at.items()}
    return cores


def initial_cores(puzzle):
    return [frozenset(bits(mask)) for mask in minimal_cores(
        [*route_cores(puzzle.case, puzzle.root, puzzle.pulled, combine_both=True),
         *hidden_route_cores(puzzle.case, puzzle.root, puzzle.pulled)]
    )]


def min_rows(puzzle, cores, margins, excluded=()):
    return minimum_hit(puzzle.rows, cores, margins, excluded=excluded)


class RepairPuzzle(RowPuzzle):
    """Rebuild the exact prefix only after segment and native propagation."""

    def query_rows(self, active, end, timer_path):
        narrowed, reason = self.narrow(active)
        if narrowed is None:
            return "UNSAT", None, active, reason
        if self.native is not None:
            tightened = self.propagate(active, end)
            if tightened is not None:
                if not tightened["root_consistent"]:
                    return "UNSAT", None, active, "native prefix"
                masks = [a & b for a, b in zip(narrowed["root_domains"],
                                               tightened["root_domains"], strict=True)]
                if not all(masks):
                    return "UNSAT", None, active, "native prefix"
                narrowed = dict(narrowed, root_domains=masks)
                key = self.prefix_witness(masks)
                if key is not None:
                    checked(self.case, key)
                    return "SAT", key, None, "propagated rows and reset"
        self.counts["narrowed_builds"] += 1
        with solver_for("stock") as solver:
            try:
                formula = with_deadline(end, lambda: PrefixReplay(
                    solver, self.case, narrowed, self.guess))
            except BranchTimeout:
                return "TIME_CAP", None, None, "narrowed prefix replay build"
            with timed_solver(solver, timer_path) as timer:
                verdict, key, _ = formula.test([], end, timer)
        return verdict, key, active, "narrowed prefix replay"

    def trim(self, core, margins, method, end):
        # A whole-message conflict can still have a smaller independently
        # proved prefix conflict. Retain every assumption unless rechecked.
        with self.limited(end):
            return self.minimize(core, margins, method)[0]


def search(case, root, proposal, mode, end, timer_path, output, native=None):
    start = awake()
    signal.signal(signal.SIGALRM, timed_out)
    guess, margins = proposal["guess"], dict(enumerate(proposal["margins"]))
    state = dict(status="BUILDING", scope="unresolved", lower_bound=0, bound_proved=None,
                 exact_row_bound=ROW_BOUND, key=None, events=[], mode=mode)

    def publish():
        write(output, state | {"awake_seconds": awake() - start})

    def report(**event):
        state["events"].append(dict(awake_seconds=round(awake() - start, 4), **event))
        publish()

    def certificate(key, freed):
        changed = [x for x in puzzle.rows if key["T"][x] != guess["T"][x]]
        assert set(changed) <= set(freed) and len(changed) >= state["lower_bound"]
        state.update(status="LEGAL_KEY", scope="full", key=key, rows_freed=sorted(freed),
                     rows_changed=changed, replay=checked(case, key))
        publish()

    def update(cores):
        hit = min_rows(puzzle, cores, margins)
        if hit is None:
            state.update(status="PROVED_KEYLESS", scope="full")
        else:
            state["lower_bound"] = max(state["lower_bound"], len(hit))
            if state["lower_bound"]:
                state["bound_proved"] = state["lower_bound"] - 1
        return hit

    with ExitStack() as stack:
        puzzle = RepairPuzzle(stack, case, root, guess, end, native)
        if root["status"] == "UNSAT":
            state.update(status="PROVED_KEYLESS", scope="full")
            report(arm="root", verdict="UNSAT")
            return
        cores = set(initial_cores(puzzle))
        hit = update(cores)
        report(arm="prefix-cores", cores=[sorted(c) for c in sorted(cores, key=lambda c: (len(c), sorted(c)))])
        if state["status"] == "PROVED_KEYLESS":
            return
        if mode == "repair":
            phase = min(end, start + BRANCH_PHASE)
            tried = set()
            while hit is not None and awake() < phase:
                choice = min_rows(puzzle, cores, margins, excluded=tried)
                if choice is None or len(choice) > ROW_BOUND:
                    break
                active = puzzle.all_rows - choice
                branch_start = awake()
                verdict, key, core, method = puzzle.query_rows(
                    active, min(phase, branch_start + BRANCH_CAP), timer_path)
                if verdict == "UNSAT":
                    core = puzzle.trim(core, margins, method, phase)
                    assert core <= active and core not in cores
                    cores = {old for old in cores if not core < old}
                    cores.add(core)
                    hit = update(cores)
                elif verdict == "TIME_CAP":
                    tried.add(choice)
                report(arm="exact-row-selection", verdict=verdict, rows_freed=sorted(choice),
                       core=sorted(core) if core is not None and verdict == "UNSAT" else None,
                       method=method, query_seconds=awake()-branch_start, counts=dict(puzzle.counts))
                if verdict == "SAT":
                    return certificate(key, choice)
                if hit is None:
                    return

        solver = stack.enter_context(solver_for("stock"))
        try:
            formula = with_deadline(end, lambda: PrefixReplay(solver, case, root, guess, match=True))
        except BranchTimeout:
            state.update(status="TIME_CAP", scope="unresolved")
            report(arm="shared-build", verdict="TIME_CAP")
            return
        state.update(formula=formula.stats(), status="SEARCHING")
        report(arm="shared-build", verdict="BUILT")
        if formula.pool.names is None:
            state.update(status="PROVED_KEYLESS", scope="full")
            publish()
            return
        for core in sorted(cores, key=lambda c: (len(c), sorted(c))):
            formula.hard_core(core)
        timer = stack.enter_context(timed_solver(solver, timer_path))

        def heartbeat():
            if awake() - heartbeat.last >= 12:
                heartbeat.last = awake()
                state["formula"] = formula.stats()
                publish()

        heartbeat.last = awake()
        if state["lower_bound"] <= ROW_BOUND:
            if mode == "repair":
                radius_end = end
                bounds = list(range(state["lower_bound"], ROW_BOUND + 1))
            else:
                radius_end = min(end, awake() + SHUFFLE_RADIUS_SECONDS)
                bounds = [k for k in SHUFFLE_RADIUS_LEVELS if state["lower_bound"] <= k]
            for index, k in enumerate(bounds):
                now = awake()
                weight = (1,)*len(bounds) if mode == "repair" else tuple(
                    2**level.bit_length() for level in bounds)
                until = now + (radius_end - now) * weight[index] / sum(weight[index:])
                if until <= now:
                    break
                verdict, key, core = formula.test(formula.at_most(k), until, timer, snapshot=heartbeat)
                state["formula"] = formula.stats()
                if verdict == "UNSAT":
                    state.update(lower_bound=max(k+1, state["lower_bound"]),
                                 bound_proved=max(k, state["bound_proved"] or 0))
                    if not core:
                        state.update(status="PROVED_KEYLESS", scope="full")
                report(arm="exact-radius", bound=k, verdict=verdict, core_size=None if core is None else len(core),
                       query_seconds=awake()-now)
                if verdict == "SAT":
                    return certificate(key, [x for x in puzzle.rows if key["T"][x] != guess["T"][x]])
                if state["status"] == "PROVED_KEYLESS":
                    return
        if mode == "repair":
            state.update(status="PROVED_ABOVE_BOUND" if state["lower_bound"] > ROW_BOUND else "TIME_CAP")
            publish()
            return

        # Scoped rankings guide the order only. The final solve receives no
        # assumptions, even after a ranked query times out.
        ranks = proposal.get("rankings")
        if ranks:
            ranked_stop = min(awake() + SHUFFLE_RANKED_SECONDS, end)
            cutoffs, pins = dict.fromkeys(formula.gates, LEVELS[0]), set()
            gates = Cuts.build(formula.pool, ranks, [])
            while awake() < ranked_stop:
                active = gates.assumptions(cutoffs, pins)
                if not active:
                    break
                verdict, key, core = formula.test(active, ranked_stop, timer, snapshot=heartbeat)
                if verdict == "SAT":
                    return certificate(key, [x for x in puzzle.rows if key["T"][x] != guess["T"][x]])
                if verdict == "TIME_CAP":
                    report(arm="ranked", verdict=verdict, restricted_rows=len(active))
                    break
                if not core:
                    state.update(status="PROVED_KEYLESS", scope="full", formula=formula.stats())
                    report(arm="ranked", verdict="UNSAT", core_size=0)
                    return
                report(arm="ranked", verdict="UNSAT", core_size=len(core),
                       **relax_core(core, active, cutoffs, pins))

        verdict, key, core = formula.test([], end, timer, snapshot=heartbeat)
        state["formula"] = formula.stats()
        if verdict == "SAT":
            return certificate(key, [x for x in puzzle.rows if key["T"][x] != guess["T"][x]])
        if verdict == "UNSAT":
            assert not core
            state.update(status="PROVED_KEYLESS", scope="full")
        else:
            state.update(status="TIME_CAP", scope="unresolved")
        report(arm="unrestricted", verdict=verdict)


def run(packet, root, proposal, timer, native_path, output, mode, invoked, cap, parent):
    assert os.getppid() == parent
    scratch = output.with_suffix(".native")
    if native_path:
        import ch1704_native
        ch1704_native.NATIVE_LIBRARY = native_path
        native = NativeRoot(scratch)
    else:
        native = None
    allowed = [packet, root, proposal, timer, output, output.with_suffix(".json.tmp")]
    if native is not None:
        allowed.extend(native.files)
        allowed.append(Path(str(native.response) + ".tmp"))
    limit_search_reads(allowed)
    limit_reads(allowed)
    search(stock.load_case(packet), read(root), read(proposal), mode,
           invoked + cap - TIMER_RESERVE, timer, output, native)
