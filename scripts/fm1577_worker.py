"""One single-threaded exact search using an allowlisted practice packet."""
import ctypes
from pathlib import Path
import sys

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import ROOT, awake, read, replay, write
from fm1577_encoding import build, witness
from sc1409_sat import FixedValues, SEED


def limit_reads(paths):
    safe = {path.resolve() for path in paths if path is not None}

    def guard(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        raw = args[0].decode() if isinstance(args[0], bytes) else args[0]
        path = Path(raw).resolve()
        if path.is_relative_to(ROOT):
            parts = path.relative_to(ROOT).parts
            if parts and parts[0] in {"generated", "scratch", "raw", "truth", "data", "results"}:
                if path not in safe:
                    raise PermissionError(f"Puzzle input outside the search allowlist: {path}")

    sys.addaudithook(guard)


def solve(law, packet, output, started, cap, root_path, blocked_path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, output, output.with_suffix(output.suffix + ".tmp"), root_path, blocked_path])
    case = load_case(packet)
    root = read(root_path) if root_path else None
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, law, root)
        formula = pool.formula
        if blocked_path and pool.names is not None:
            previous = read(blocked_path)["certificate"]
            assert any(x is None for body in case.crib for x in body)
            assert replay(read(packet), previous, law) == len(case.ciphertext)
            pool.block_text(previous["plaintext"])
            assert not any(pool.blocked.values())
        solver.set_phases(formula.phases)
        initial = formula.counts()
        families = formula.family_counts()
        fixed = FixedValues(solver)
        native, values = NativeCounts(fixed), ProjectedModel(fixed)
        consistent, implied = solver.propagate()
        assert not implied
        built = awake() - started
        first_model, last = None, 0
        certificate = None
        status = "CAPPED" if consistent else "UNSAT"
        if pool.names is None:
            status = "UNSAT_ROOT"

        def snapshot():
            nonlocal last
            last = awake()
            write(output, dict(status=status, law=law, elapsed=last - started,
                               build_and_root_seconds=built, initial_cnf=initial,
                               current_cnf=formula.counts(), initial_families=families,
                               topology=dict(pool.topology), native_clauses=native.counts(),
                               sat=solver.accum_stats(), first_model_seconds=first_model,
                               peak_rss_bytes=peak_rss(), certificate=certificate))

        snapshot()
        while status == "CAPPED" and awake() < started + cap - .3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            found = solver.solve_limited()
            if found is False:
                status = "UNSAT"
            elif found is True:
                first_model = awake() - started
                certificate, _ = witness(pool, values)
                assert replay(read(packet), certificate, law) == len(case.ciphertext)
                assert pool.text_key(certificate["plaintext"]) not in pool.blocked
                status = "SAT"
            if awake() - last >= 4:
                snapshot()
        snapshot()


if __name__ == "__main__":
    law, packet, output, start, cap, root, blocked = sys.argv[1:]
    solve(law, Path(packet), Path(output), float(start), float(cap),
          None if root == "-" else Path(root), None if blocked == "-" else Path(blocked))
