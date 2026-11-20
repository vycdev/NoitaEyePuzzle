"""Fully materialize the compact L1249 formula before synthetic puzzle search."""
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula, NativeCounts, ProjectedModel, peak_rss
from cl1466_engine import load_case
from dc1483_lean import compact_layout
from ds1484_packets import replay
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import awake
from sc1409_sat import FixedValues, SEED


class EmptyEmission(Exception):
    """An emitted glyph is unavailable at every reader site."""

def materialize(encoding, arm):
    if encoding.names is None:
        return
    if arm == "E2":
        # Keep each round's next 16 positions together across all messages.
        block = 16
        paths = encoding.paths
        for start in range(0, max(len(p) - 1 for p in paths), block):
            for path in paths:
                end = min(start + block, len(path) - 1)
                if end > start:
                    encoding.extend(path[start:end + 1], end - start)
    else:
        encoding.prepare("A")
    assert all(edge in encoding.letters for path in encoding.paths for edge in path[1:])


def build(solver, case, root, arm):
    encoding_type, arguments, _, _, _ = compact_layout("adaptive", case, root)
    formula = MeteredFormula(solver)
    class GuardedEncoding(encoding_type):
        def emit(self, edge):
            choices = super().emit(edge)
            if not choices:
                raise EmptyEmission(edge)
            return choices

    encoding = GuardedEncoding(formula, case, root, *arguments)
    try:
        materialize(encoding, arm)
    except EmptyEmission as error:
        encoding.empty_emission = error.args[0]
        return encoding
    if arm == "E+P":
        from w4r1482_paths import add_prefix_paths
        add_prefix_paths(encoding, root)
    return encoding


def decode(encoding, values):
    """Read the already-constrained text from the model and audit it independently."""
    key, pushes = encoding.candidate(values)
    text = [[next(letter for letter, lit in encoding.letters[edge].items() if lit in values)
             for edge in path[1:]] for path in encoding.paths]
    key["plaintext"] = text
    replay(encoding.case.packet(), key)
    assert all(key["q"][i] == glyph for i, glyph in encoding.case.names.items())
    assert all(key["T"][i] == row for i, row in encoding.case.moves.items())
    return key, pushes


def solve(case, root, output, deadline, limit, started, invoked, arm):
    assert arm in {"E", "E2", "E+P"}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        encoding = build(solver, case, root, arm)
        formula = encoding.formula
        if hasattr(encoding, "empty_emission"):
            write(output, dict(status="UNSAT", arm=arm, certificates=[],
                               empty_emission=list(encoding.empty_emission),
                               solver_startup_seconds=started - invoked,
                               elapsed=awake() - started, peak_rss_bytes=peak_rss()))
            return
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
                               replay_rejections=rejections, certificates=certificates))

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
                    encoding.block_text(text)
                snapshot()
            if awake() - last >= 4:
                snapshot()
        snapshot()


if __name__ == "__main__":
    started = awake()
    packet, root, output, deadline, limit, invoked, arm = sys.argv[1:]
    solve(load_case(packet), read(root), Path(output), float(deadline), int(limit), started, float(invoked), arm)
