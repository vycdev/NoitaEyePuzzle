"""Evaluate the frozen range formula and publish only its decision."""

import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time

from eb2125_protocol import CAP, CONSISTENT, LANE1, MEMORY, REFUTED, SIZES, audit_imports, read


def decision(model, progress, observe):
    """Check the same lazy move clauses without extracting a reset, sites, or text."""
    while True:
        progress()
        model.solver.conf_budget(1000)
        possible = model.solver.solve_limited()
        if possible is None:
            continue
        if not possible:
            return None
        assignment = bytearray(value > 0 for value in [0, *model.solver.get_model()])
        move = [next(source for source, lit in row.items() if lit is None or assignment[lit])
                for row in model.moves]
        if not model.complete(assignment, move):
            return sum(dest != source for dest, source in enumerate(move))
        observe()


def evaluate(case):
    from jl1966_cases import at_zero
    from jl1966_model import next_key
    from sf2097_model import build

    model = build(at_zero(case), "first")
    try:
        size = next_key(model)
        if size is not None:
            assert size in SIZES
            return dict(status=CONSISTENT, consistent_size=size)
        shape = model.shape()
        return dict(status=REFUTED, proof_horizon=shape.get("active_horizon"),
                    crib_closure=shape.get("initial_conflict"))
    finally:
        model.solver.delete()


def emit(value):
    print(json.dumps(value, separators=(",", ":"), allow_nan=False), flush=True)


def main():
    build, protocol_path = map(Path, sys.argv[1:])
    sys.path.insert(0, str(LANE1 / "scripts"))
    import jl1966_model
    import jl1966_cases
    import mf1956_worker as guard
    import pysolvers
    import sf2097_model

    protocol = read(protocol_path)
    audit_imports(protocol)
    assert str(Path(pysolvers.__file__)) == protocol["backend"]["path"]
    guard.WORK = build
    private_vm = guard.check_limit()
    assert 0 < private_vm <= MEMORY
    # Keep the frozen incremental horizons, solver, budgets and lazy cuts.
    jl1966_model.joint_key = decision
    signal.signal(signal.SIGPROF, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_PROF, 0)
    emit(dict(ready=True, private_vm=private_vm, cpu_total=process_time(),
              cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU))))
    for line in sys.stdin:
        started = process_time()
        signal.setitimer(signal.ITIMER_PROF, CAP)
        result = evaluate(json.loads(line))
        used = process_time()
        signal.setitimer(signal.ITIMER_PROF, 0)
        emit(dict(result, cpu_s=used - started, cpu_total=used))


if __name__ == "__main__":
    main()
