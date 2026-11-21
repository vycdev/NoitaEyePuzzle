"""Answer-free continuation policies for the fully materialized E+P puzzle."""
from collections import Counter
from time import process_time

from sc1409_replay_sat import TRUE, FALSE


class Continuation:
    panel_size = 4
    pulse_calls = 256

    def __init__(self, encoding, solver, policy):
        self.encoding = encoding
        self.solver = solver
        self.policy = policy
        self.sites = {}
        self.first_pulse_sites = set()
        for crib, path in zip(encoding.case.crib, encoding.paths, strict=True):
            hidden_index = 0
            for known, edge in zip(crib, path[1:], strict=True):
                if known is None:
                    if len(encoding.letters[edge]) > 1:
                        self.sites[edge] = encoding.letters[edge]
                        if hidden_index % 2 == 0:
                            self.first_pulse_sites.add(edge)
                    hidden_index += 1
        self.panel = []
        self.trace = []
        self.guard = None
        self.calls = 0

    def retire(self, reason):
        if self.guard is not None:
            with self.encoding.formula.section("escape"):
                self.encoding.formula.add(-self.guard)
            self.trace[-1].update(outcome=reason, calls=self.calls)
            self.guard = None

    def solve(self, *, limited):
        solve = self.solver.solve_limited if limited else self.solver.solve
        if self.guard is None:
            return solve()
        self.calls += 1
        result = solve(assumptions=[self.guard])
        if result is False or (result is None and self.calls == self.pulse_calls):
            self.retire("branch_exhausted" if result is False else "pulse_cap")
            return None
        return result

    def after_text(self, text):
        self.retire("certificate")
        self.encoding.block_text(text)
        panel_text = {}
        for line, path in zip(text, self.encoding.paths, strict=True):
            for letter, edge in zip(line, path[1:], strict=True):
                if edge in self.sites:
                    panel_text[edge] = letter
        self.panel = (self.panel + [panel_text])[-self.panel_size:]
        if self.policy == "consensus":
            literals = []
            for edge, options in self.sites.items():
                if len(self.panel) == 1 and edge not in self.first_pulse_sites:
                    continue
                letter = panel_text[edge]
                if all(sample[edge] == letter for sample in self.panel):
                    literal = options[letter]
                    if literal not in (TRUE, FALSE):
                        literals.append(-literal)
            if literals:
                with self.encoding.formula.section("escape"):
                    self.guard = self.encoding.formula.fresh()
                    self.encoding.formula.add(-self.guard, *literals)
                self.calls = 0
                self.trace.append(dict(kind=self.policy, sites=len(literals), outcome="active"))
        elif self.policy == "phase":
            phases = {}
            for edge, options in self.sites.items():
                counts = Counter(sample[edge] for sample in self.panel)
                (majority, support), = counts.most_common(1)
                if support * 2 <= len(self.panel):
                    continue
                alternate = min((letter for letter in options if letter != majority),
                                key=lambda letter: (counts[letter], letter))
                for letter, literal in options.items():
                    if literal not in (TRUE, FALSE):
                        phases[abs(literal)] = literal if letter == alternate else -literal
            if phases:
                self.solver.set_phases(list(phases.values()))
            self.trace.append(dict(kind=self.policy, phase_variables=len(phases),
                                   cpu_at_update=process_time()))


# The initial formula and search loop follow kn25_1493_eager.solve.
# The only search changes are the continuation call and the post-text policy.
from pysat.solvers import Cadical300

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from kn25_1493_eager import decode
from sc1409_replay_io import text_hash
from sc1409_replay_sat import awake
from sc1409_sat import FixedValues, SEED


def solve(case, root, output, deadline, limit, started, invoked, arm, policy, build, write):
    assert arm in {"E", "E2", "E+P"}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        encoding = build(solver, case, root, arm)
        formula = encoding.formula
        solver.set_phases(formula.phases)
        initial = formula.counts()
        initial_families = formula.family_counts()
        fixed = FixedValues(solver)
        native = NativeCounts(fixed)
        model = ProjectedModel(fixed)
        consistent, implied = solver.propagate()
        assert not implied
        before = encoding.fixed(fixed) if consistent else {}
        assert not solver.accum_stats()["conflicts"]
        build_elapsed = awake() - started
        initial_peak = peak_rss()
        first_model = None
        models = rejections = 0
        certificates = []
        status = "CAPPED" if consistent else "UNSAT"
        if encoding.names is None:
            status = "UNSAT_ROOT"
        last = started
        previous_fixed = before

        def snapshot():
            nonlocal last, previous_fixed
            last = awake()
            if status in {"CAPPED", "TEXT_LIMIT"}:
                previous_fixed = encoding.fixed(fixed)
            assert not encoding.deferred
            write(output, dict(status=status, arm=arm, initial_cnf=initial, current_cnf=formula.counts(),
                               initial_families=initial_families, families=formula.family_counts(),
                               topology=dict(encoding.topology), native_clauses=native.counts(),
                               solver_startup_seconds=started - invoked, build_and_root_seconds=build_elapsed,
                               elapsed=last - started, initial_peak_rss_bytes=initial_peak, peak_rss_bytes=peak_rss(),
                               sat=solver.accum_stats(), root_fixed=before, fixed=previous_fixed,
                               first_model_seconds=first_model, complete_sat_models=models,
                               replay_rejections=rejections, certificates=certificates,
                               continuation=continuation.trace if continuation else []))

        continuation = Continuation(encoding, solver, policy) if consistent and encoding.names is not None else None
        snapshot()
        while status == "CAPPED" and awake() < deadline - .3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            result = continuation.solve(limited=True)
            if result is False:
                status = "EXHAUSTED" if certificates else "UNSAT"
            elif result is True:
                models += 1
                if first_model is None:
                    first_model = awake() - invoked
                try:
                    key, _ = decode(encoding, model)
                except (AssertionError, IndexError, KeyError, StopIteration, ValueError):
                    rejections += 1
                    status = "REPLAY_ERROR"
                    snapshot()
                    raise
                text = key["plaintext"]
                assert encoding.text_key(text) not in encoding.blocked
                certificates.append(dict(witness=key, seconds=awake() - started,
                                         peak_rss_bytes=peak_rss(), text_sha256=text_hash(text)))
                if limit and len(certificates) >= limit:
                    status = "TEXT_LIMIT"
                else:
                    continuation.after_text(text)
                snapshot()
            if awake() - last >= 4:
                snapshot()
        snapshot()


