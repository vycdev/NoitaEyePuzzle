"""First-certificate searches with temporary assumptions on frozen puzzle formulas."""

from contextlib import ExitStack
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

from mp1575_runtime import ROOT, WORK, awake

from cg1426_pool import ProjectedModel, peak_rss
from cl1466_engine import load_case
from ds1484_packets import legal_row
import kn25_1493_eager as eager
from pysat.solvers import Cadical300
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED


def compact_components():
    sys.path.insert(0, str(WORK / "frozen"))
    import ck1571_transport
    import dt1568_paths
    return ck1571_transport, dt1568_paths


def solver_type(variant):
    if variant == "compact":
        transport, _ = compact_components()
        return transport.CheckedCadical
    assert variant == "stock"
    return Cadical300


def build(solver, case, root, variant):
    with ExitStack() as stack:
        if variant == "compact":
            transport, paths = compact_components()
            import w4r1482_paths
            stack.enter_context(patch.object(eager, "compact_layout", transport.compact_layout))
            if case.n > 64:
                stack.enter_context(patch.object(w4r1482_paths, "add_prefix_paths", paths.add_prefix_paths))
        model = eager.build(solver, case, root, "E+P")
    if variant == "compact":
        solver.attach(model)
    return model


def assumptions(model, spec):
    names, rows = spec.get("names", []), spec.get("rows", [])
    if not names and not rows:
        return [], 0
    if model.names is None:
        assert not model.case.names or all(model.case.names.get(s, g) == g for s, g in names)
        return [FALSE], 0  # The frozen encoding has already emitted an empty clause.
    lits = [model.names.forward[slot].get(glyph, FALSE) for slot, glyph in names]
    for letter, row in rows:
        assert legal_row(row, letter, model.case.readers, model.case.n)
        move = model.moves[letter]
        lits.extend(move.inverse[new].get((old + 1) % model.case.n, FALSE)
                    for new, old in enumerate(row))
    return list(dict.fromkeys(lit for lit in lits if lit != TRUE)), lits.count(FALSE)


def audit_key(key, spec):
    assert all(key["q"][slot] == glyph for slot, glyph in spec.get("names", []))
    assert all(key["T"][letter] == row for letter, row in spec.get("rows", []))


def run(variant, packet, root_path, oracle, output, invoked, deadline):
    invoked, deadline = float(invoked), float(deadline)
    allowed = {Path(p).resolve() for p in (packet, root_path, oracle, output, output + ".tmp")}
    project_generated = ROOT / "generated"
    frozen = (WORK / "frozen").resolve()

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(project_generated) and not (path in allowed or path.is_relative_to(frozen)):
                raise PermissionError(f"Search opened undeclared practice data: {path}")

    sys.addaudithook(guard)
    case, root, spec = load_case(packet), read(root_path), read(oracle)
    with solver_type(variant)() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, variant)
        formula = model.formula
        solver.set_phases(formula.phases)
        initial = formula.counts()
        initial_families = formula.family_counts()
        given, missing = assumptions(model, spec)
        assert not missing or spec["kind"] == "wrong"
        built = awake() - invoked
        initial_rss = peak_rss()
        answer = None
        first = first_cpu = None
        status = "SEARCHING"
        last = 0.0

        def snapshot():
            nonlocal last
            last = awake()
            write(output, dict(status=status, initial_cnf=initial, current_cnf=formula.counts(),
                               initial_families=initial_families, topology=dict(model.topology),
                               build_seconds=built, build_rss_bytes=initial_rss,
                               elapsed_seconds=last - invoked, cpu_seconds=process_time(),
                               supplied_slots=len(spec.get("names", [])),
                               supplied_letters=[letter for letter, _ in spec.get("rows", [])],
                               assumption_literals=len(given), absent_assumptions=missing,
                               false_literal_supplied=FALSE in given,
                               first_certificate_awake_seconds=first,
                               first_certificate_cpu_seconds=first_cpu,
                               sat=solver.accum_stats(), witness=answer))

        snapshot()
        while awake() < deadline - .3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            result = solver.solve_limited(assumptions=given)
            if result is False:
                status = "UNSAT"
                break
            if result is True:
                key, _ = eager.decode(model, ProjectedModel(FixedValues(solver)))
                audit_key(key, spec)
                answer = dict(key=key, text_sha256=text_hash(key["plaintext"]))
                first, first_cpu = awake() - invoked, process_time()
                status = "CERTIFIED"
                break
            if awake() - last >= 4:
                snapshot()
        if status == "SEARCHING":
            status = "CAPPED"
        snapshot()


if __name__ == "__main__":
    run(*sys.argv[1:])
