"""Eager deck transport and prefix card paths for synthetic W4 puzzles."""
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula, NativeCounts, ProjectedModel, peak_rss
from cl1466_engine import load_case
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import awake
from sc1409_sat import FixedValues, SEED
from w4c1471_grade import w4_physical
from w4l1473_engine import ladder_layout
from w4r1482_paths import add_prefix_paths

FULL = "E+P"
LATE = "E5-9+P"


def replay_inputs(packet, root):
    return load_case(packet), read(root)


def materialize(encoding, arm):
    if encoding.names is None:
        return
    if arm == FULL:
        encoding.prepare("A")
        assert all(edge in encoding.letters for path in encoding.paths for edge in path[1:])
    else:
        assert arm == LATE
        for i, (crib, path) in enumerate(zip(encoding.case.crib, encoding.paths, strict=True)):
            anchored = max((j + 1 for j, letter in enumerate(crib) if letter is not None),
                           default=0)
            encoding.extend(path, len(crib) if i >= 4 else min(len(crib), anchored + 1))


def build(solver, case, root, arm):
    encoding_type, arguments, _, _, _ = ladder_layout("C", "adaptive", case, root)
    formula = MeteredFormula(solver)
    encoding = encoding_type(formula, case, root, *arguments)
    materialize(encoding, arm)
    add_prefix_paths(encoding, root)
    return encoding


def decode(encoding, values, arm=FULL):
    """Cross-check constrained reads against independent physical replay."""
    key, pushes = encoding.candidate(values)
    if arm == FULL:
        text = [[next(letter for letter, lit in encoding.letters[edge].items() if lit in values)
                 for edge in path[1:]] for path in encoding.paths]
    else:
        text, failures = encoding.trace(key, pushes, values)
        if failures:
            for path, index, prefix, glyph in failures:
                encoding.extend(path, index + 1)
                encoding.explain(key, pushes, path, index, prefix, glyph)
            return None, None
    key["plaintext"] = text
    w4_physical(encoding.case.packet(), key, text, encoding.case.names, encoding.case.moves)
    return key, pushes


def solve(case, root, output, deadline, limit, started, invoked, arm):
    assert arm in {FULL, LATE}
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
        models = rejections = partial_rejections = duplicates = 0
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
            if arm == FULL:
                assert not encoding.deferred
            write(output, dict(status=status, arm=arm, initial_cnf=initial, current_cnf=formula.counts(),
                               initial_families=initial_families, families=formula.family_counts(),
                               topology=dict(encoding.topology), native_clauses=native.counts(),
                               solver_startup_seconds=started - invoked, build_and_root_seconds=build_elapsed,
                               elapsed=last - started, initial_peak_rss_bytes=initial_peak, peak_rss_bytes=peak_rss(),
                               sat=solver.accum_stats(), root_fixed=before, fixed=previous_fixed,
                               first_model_seconds=first_model, complete_sat_models=models,
                               replay_rejections=rejections, partial_rejections=partial_rejections,
                               duplicate_text_models=duplicates, certificates=certificates))

        snapshot()
        while status == "CAPPED" and awake() < deadline - .3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            result = solver.solve_limited()
            if result is False:
                status = "EXHAUSTED" if certificates else "UNSAT"
            elif result is True:
                models += 1
                if first_model is None:
                    first_model = awake() - invoked
                try:
                    key, pushes = decode(encoding, model, arm)
                except (AssertionError, IndexError, KeyError, StopIteration, ValueError):
                    rejections += 1
                    status = "REPLAY_ERROR"
                    snapshot()
                    raise
                if key is None:
                    partial_rejections += 1
                    if awake() - last >= 4:
                        snapshot()
                    continue
                text = key["plaintext"]
                if encoding.text_key(text) in encoding.blocked:
                    assert arm == LATE
                    duplicates += 1
                    encoding.refine_duplicate(text, key, pushes, model)
                    if awake() - last >= 4:
                        snapshot()
                    continue
                certificates.append(dict(witness=key, seconds=awake() - started,
                                         peak_rss_bytes=peak_rss(), text_sha256=text_hash(text)))
                if limit and len(certificates) >= limit:
                    status = "TEXT_LIMIT"
                else:
                    encoding.block_text(text)
                snapshot()
            if awake() - last >= 4:
                snapshot()
        snapshot()


if __name__ == "__main__":
    started = awake()
    packet, root, output, deadline, limit, invoked, arm = sys.argv[1:]
    solve(*replay_inputs(packet, root), Path(output), float(deadline), int(limit), started, float(invoked), arm)
