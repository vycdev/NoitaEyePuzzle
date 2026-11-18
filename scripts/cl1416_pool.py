"""Exact projected text blocking for the lazy L1249 puzzle solver."""
from collections import Counter
from pathlib import Path
import resource
import sys

from pysat.solvers import Cadical300

from nm1399_run import physical
from sc1409_replay_io import parse, read, text_hash, write
from sc1409_replay_sat import TRUE, Formula, awake
from sc1409_sat import SEED, CountOnly, Encoding, FixedValues

# Calibrated against the pushed B control and the 1409 A memory-watchdog
# endpoint. The estimate budgets 24 hidden emissions per message, more than
# the 169 total suffix links materialized before B's first 1409 certificate.
# The actual incremental search may extend further and is always watched.
BUDGETED_HIDDEN_PER_MESSAGE = 24
ESTIMATE_PRICES = dict(variables=160, clauses=135, literals=30)
ESTIMATE_RESERVE = 512 << 20


class TextPool(Encoding):
    def __init__(self, formula, case, root):
        super().__init__(formula, case, root)
        self.blocked = {}
        self.deferred = {}

    @staticmethod
    def text_key(text):
        return tuple(map(tuple, text))

    def block_text(self, text):
        """Forbid all keys yielding this text, including unseen key variants.

        An unencoded emission gets a deferred fixed-path match literal. Its
        reference path uses the certificate's letters. Any different legal
        text either differs at an encoded emission, or has a first difference
        at a deferred emission whose fixed-path match can be false.
        """
        clause, missing, seen = [], [], set()
        for message, (crib, path, line) in enumerate(zip(self.case.crib, self.paths, text, strict=True)):
            prefix = ()
            for position, (known, edge, letter) in enumerate(zip(crib, path[1:], line, strict=True)):
                prefix += (letter,)
                if known is not None or edge in seen:
                    continue
                seen.add(edge)
                if edge in self.letters:
                    lit = self.letters[edge][letter]
                else:
                    ref = (edge, prefix)
                    if ref not in self.deferred:
                        self.deferred[ref] = self.formula.fresh()
                    lit = self.deferred[ref]
                    missing.append((message, position, lit))
                clause.append(-lit)
        self.blocked[self.text_key(text)] = missing
        self.formula.add(*clause)
        self.topology["text_blocking_clauses"] += 1
        self.topology["deferred_match_literals"] = len(self.deferred)

    def refine_duplicate(self, text, key, pushes, values):
        """Force each falsely denied reference emission by its exact card path."""
        learned = 0
        for message, position, lit in self.blocked[self.text_key(text)]:
            if lit in values:
                continue
            glyph = self.case.ciphertext[message][position]
            slot = key["q"].index(glyph)
            support = {self.names.forward[slot][glyph]}
            for letter in text[message][:position]:
                new = pushes[letter][slot]
                support.add(self.moves[letter].forward[slot][new])
                slot = new
            assert slot == self.readers[text[message][position]]
            self.formula.add(lit, *(-item for item in sorted(support) if item != TRUE))
            learned += 1
        # The known-model segment already agreed, so the blocking clause
        # could only be satisfied by at least one falsely denied emission.
        assert learned
        self.topology["deferred_match_refinements"] += learned


def estimate(case, root, output):
    formula = Formula(CountOnly())
    encoding = Encoding(formula, case, root)
    encoding.prepare("B")
    initial = formula.counts()
    if encoding.names is not None:
        for crib, path in zip(case.crib, encoding.paths, strict=True):
            known = next((i for i, value in enumerate(crib) if value is None), len(crib))
            encoding.extend(path, min(len(crib), known + BUDGETED_HIDDEN_PER_MESSAGE))
    budgeted = formula.counts()
    amount = ESTIMATE_RESERVE + sum(budgeted[k] * price for k, price in ESTIMATE_PRICES.items())
    write(output, dict(initial_cnf=initial, budgeted_cnf=budgeted,
                       estimated_bytes=amount, reserve_bytes=ESTIMATE_RESERVE,
                       prices=ESTIMATE_PRICES, hidden_emissions_per_message=BUDGETED_HIDDEN_PER_MESSAGE,
                       topology=dict(encoding.topology),
                       count_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))


def solve(case, root, output, deadline, limit, started, invoked):
    output = output.resolve()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        formula = Formula(solver)
        encoding = TextPool(formula, case, root)
        encoding.prepare("B")
        solver.set_phases(formula.phases)
        initial = formula.counts()
        if encoding.names is None:
            write(output, dict(status="UNSAT_ROOT", initial_cnf=initial, certificates=[],
                               elapsed=awake() - started))
            return
        get = FixedValues(solver)
        consistent, implied = solver.propagate()
        assert not implied
        before = encoding.fixed(get) if consistent else {}
        assert not solver.accum_stats()["conflicts"]
        build_elapsed = awake() - started
        models = rejected = duplicate_models = 0
        path_sizes = Counter()
        certificates = []
        best_replay = [0] * len(case.ciphertext)
        status = "CAPPED" if consistent else "UNSAT"
        last = started
        previous_fixed = before

        def snapshot():
            nonlocal last
            last = awake()
            live = encoding.fixed(get) if status not in ("UNSAT", "EXHAUSTED") else previous_fixed
            write(output, dict(status=status, initial_cnf=initial, current_cnf=formula.counts(),
                               topology=dict(encoding.topology), elapsed=last - started,
                               solver_startup_seconds=started - invoked,
                               build_and_root_seconds=build_elapsed, sat=solver.accum_stats(),
                               root_fixed=before, fixed=live, complete_sat_models=models,
                               rejected_partial_models=rejected, duplicate_text_models=duplicate_models,
                               learned_path_clause_lengths=path_sizes,
                               deepest_model_replay_by_message=best_replay, certificates=certificates,
                               peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
            return live

        snapshot()
        while status == "CAPPED" and awake() < deadline - 0.3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            result = solver.solve_limited()
            if result is False:
                status = "EXHAUSTED" if certificates else "UNSAT"
                break
            if result is True:
                models += 1
                values = set(lit for lit in solver.get_model() if lit > 0)
                key, pushes = encoding.candidate(values)
                text, failures = encoding.trace(key, pushes, values)
                best_replay[:] = [max(old, len(row)) for old, row in zip(best_replay, text, strict=True)]
                if failures:
                    rejected += 1
                    for path, index, partial, glyph in failures:
                        encoding.extend(path, index + 1)
                        path_sizes[encoding.explain(key, pushes, path, index, partial, glyph)] += 1
                elif encoding.text_key(text) in encoding.blocked:
                    duplicate_models += 1
                    encoding.refine_duplicate(text, key, pushes, values)
                else:
                    key["plaintext"] = text
                    physical(case.packet(), key, text, case.names, case.moves)
                    certificates.append(dict(witness=key, seconds=awake() - started, text_sha256=text_hash(text)))
                    previous_fixed = snapshot()
                    if limit and len(certificates) >= limit:
                        status = "TEXT_LIMIT"
                        break
                    encoding.block_text(text)
            if awake() - last >= 4:
                previous_fixed = snapshot()
        snapshot()


if __name__ == "__main__":
    started = awake()
    method, variant, path, root_path, output_path, *settings = sys.argv[1:]
    assert variant == "B"
    case, root, output = parse(path), read(root_path), Path(output_path)
    if method == "estimate":
        estimate(case, root, output)
    else:
        assert method == "solve"
        solve(case, root, output, float(settings[0]), int(settings[1]), started, float(settings[2]))
