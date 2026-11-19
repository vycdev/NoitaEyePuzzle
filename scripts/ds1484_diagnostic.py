"""Record first full-replay results and where rejected synthetic models stop."""
from collections import Counter
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula, NativeCounts, ProjectedModel, peak_rss
from cl1466_engine import load_case
from dc1483_lean import lean_layout
from nm1399_run import physical
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import awake
from sc1409_sat import SEED, FixedValues


def solve(case, root, output, deadline, limit, started, invoked, rejected_limit):
    output = output.resolve()
    encoding_type, arguments, options, project, policy = lean_layout("adaptive", case, root)
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        formula = MeteredFormula(solver)
        encoding = encoding_type(formula, case, root, *arguments)
        encoding.prepare("B")
        initial_families = formula.family_counts()
        solver.set_phases(formula.phases)
        initial = formula.counts()
        if encoding.names is None:
            write(output, dict(status="UNSAT_ROOT", initial_cnf=initial, current_cnf=initial,
                               families=initial_families, initial_families=initial_families,
                               native_clauses={}, certificates=[], elapsed=awake() - started, policy=policy))
            return
        get = FixedValues(solver)
        native = NativeCounts(get)
        model = ProjectedModel(get) if project else None
        consistent, implied = solver.propagate()
        assert not implied
        before = encoding.fixed(get) if consistent else {}
        assert not solver.accum_stats()["conflicts"]
        build_elapsed = awake() - started
        initial_peak_rss = peak_rss()
        models = rejected = duplicate_models = 0
        first_model_seconds = None
        path_sizes = Counter()
        rejection_trace = []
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
                               initial_families=initial_families, families=formula.family_counts(),
                               native_clauses=native.counts(), policy=policy,
                               solver_startup_seconds=started - invoked,
                               build_and_root_seconds=build_elapsed, sat=solver.accum_stats(),
                               first_model_seconds=first_model_seconds,
                               initial_peak_rss_bytes=initial_peak_rss,
                               root_fixed=before, fixed=live, complete_sat_models=models,
                               rejected_partial_models=rejected, duplicate_text_models=duplicate_models,
                               learned_path_clause_lengths=path_sizes, rejection_trace=rejection_trace,
                               deepest_model_replay_by_message=best_replay, certificates=certificates,
                               peak_rss_bytes=peak_rss()))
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
                if first_model_seconds is None:
                    first_model_seconds = awake() - invoked
                models += 1
                values = model if project else {lit for lit in solver.get_model() if lit > 0}
                key, pushes = encoding.candidate(values)
                text, failures = encoding.trace(key, pushes, values)
                message_index = {id(path): i for i, path in enumerate(encoding.paths, 1)}
                best_replay[:] = [max(old, len(row)) for old, row in zip(best_replay, text, strict=True)]
                if failures:
                    rejected += 1
                    rejection_trace.append(dict(
                        model=models, conflicts=solver.accum_stats()["conflicts"],
                        seconds=awake() - invoked,
                        failures=[[message_index[id(path)], index + 1] for path, index, _, _ in failures],
                        replayed_lengths=list(map(len, text)),
                    ))
                    for path, index, partial, glyph in failures:
                        encoding.extend(path, index + 1)
                        path_sizes[encoding.explain(key, pushes, path, index, partial, glyph)] += 1
                    if rejected and rejected == rejected_limit:
                        status = "REJECTION_LIMIT"
                        break
                elif encoding.text_key(text) in encoding.blocked:
                    duplicate_models += 1
                    encoding.refine_duplicate(text, key, pushes, values)
                else:
                    key["plaintext"] = text
                    physical(case.packet(), key, text, case.names, case.moves)
                    certificates.append(dict(witness=key, seconds=awake() - started,
                                             peak_rss_bytes=peak_rss(), text_sha256=text_hash(text)))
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
    packet, root, output, deadline, limit, invoked, rejected_limit = sys.argv[1:]
    solve(load_case(packet), read(root), Path(output), float(deadline), int(limit), started, float(invoked), int(rejected_limit))
