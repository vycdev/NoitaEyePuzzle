"""Load the committed frozen or compact puzzle formula in a single child."""
import ctypes
import os
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, read, write


def initialize():
    # The 1571 entry point normally changes its temporary paths at import.
    # Retain our controller's inherited workspace when importing its builder.
    import ck1571_runtime
    with patch.object(ck1571_runtime, "setup"):
        import ck1571_worker
    return ck1571_worker


def keyed(encoder, packet, root_path, answer, output):
    frozen = initialize()
    case, root, truth = frozen.load_case(packet), read(root_path), read(answer)
    assert len(frozen.replay(case.packet(), truth)) == 1027
    solver_type = frozen.CheckedCadical if encoder == "compact" else frozen.Cadical300
    with solver_type() as solver:
        solver.configure({"seed": frozen.SEED})
        started = awake()
        model = frozen.build(solver, case, root, encoder)
        load_seconds, load_rss = awake() - started, frozen.peak_rss()
        given = frozen.assumptions(model, truth)
        assert frozen.FALSE not in given and solver.solve(assumptions=given)
        witness, _ = frozen.extract(model, solver, "eager")
        assert witness == truth
        write(output, dict(status="SAT", cnf=model.formula.counts(), messages=9,
                           load_awake_seconds=load_seconds, load_peak_rss_bytes=load_rss,
                           conflicts=solver.accum_stats()["conflicts"]))


def solve(encoder, packet, root_path, output, cap, launched, controller_pid):
    def check_parent():
        if os.getppid() != int(controller_pid):
            raise SystemExit("Puzzle job controller exited")

    check_parent()
    started = awake()
    allowed = {Path(p).resolve() for p in (packet, root_path, output, output + ".tmp")}

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if (path.is_relative_to(ROOT / "generated") or
                    path.is_relative_to(ROOT / "results")) and path not in allowed:
                raise PermissionError(f"Solver tried to open an unexported file: {path}")

    sys.addaudithook(guard)
    frozen = initialize()
    eager = frozen.eager
    case, root = frozen.load_case(packet), read(root_path)
    original_build = eager.build
    first_cpu = None

    def attach(solver, case, root, arm):
        model = original_build(solver, case, root, arm)
        if isinstance(solver, frozen.CheckedCadical):
            solver.attach(model)
        return model

    def snapshot(path, record):
        nonlocal first_cpu
        check_parent()
        cpu = process_time()
        if record["certificates"] and first_cpu is None:
            first_cpu = cpu
        record.update(first_certificate_cpu_seconds=first_cpu, cpu_seconds=cpu)
        write(path, record)

    solver = frozen.CheckedCadical if encoder == "compact" else frozen.Cadical300
    with (frozen.formula_scope(case, encoder), patch.object(eager, "Cadical300", solver),
          patch.object(eager, "build", attach), patch.object(eager, "write", snapshot)):
        eager.solve(case, root, Path(output), float(launched) + float(cap) - 1,
                    1, started, float(launched), "E+P")


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    action, *args = sys.argv[1:]
    {"keyed": keyed, "solve": solve}[action](*args)
