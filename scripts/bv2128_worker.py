"""Run the unchanged frozen range decision on one or two allowed intervals."""
import json
from pathlib import Path
import resource
import signal
import sys
from time import process_time

from bv2128_protocol import CAP, CONSISTENT, LANE1, MEMORY, REFUTED, RANGES, read
from eb2125_worker import decision, emit
from rc2124_protocol import audit_imports


def range_decision(case, bounds):
    from jl1966_cases import at_zero
    from jl1966_model import next_key
    from sf2097_model import build

    case = dict(case, width=list(bounds))
    model = build(at_zero(case), "first")
    try:
        size = next_key(model)
        if size is not None:
            assert bounds[0] <= size <= bounds[1]
            return dict(status=CONSISTENT, consistent_size=size)
        shape = model.shape()
        return dict(status=REFUTED, reason=shape.get("initial_conflict") or "SAT proof",
                    proof_horizon=shape.get("active_horizon"))
    finally:
        model.solver.delete()


def clock_zero_matches(case):
    """A shared reset and injective readers give the same initial equality partition."""
    pairs = {(glyphs[0], crib[0]) for glyphs, crib in
             zip(case["ciphertext"], case["pattern"], strict=True)}
    return len({g for g, _ in pairs}) == len(pairs) == len({a for _, a in pairs})


def evaluate(case, variant):
    if variant == "V2" and not clock_zero_matches(case):
        return dict(status=REFUTED, reason="Clock-zero equality partition")
    results = {}
    for low, high in RANGES[variant]:
        row = range_decision(case, (low, high))
        results[f"{low}-{high}"] = row
        if row["status"] == CONSISTENT:
            return dict(status=CONSISTENT, consistent_size=row["consistent_size"], ranges=results)
    reasons = {row["reason"] for row in results.values()}
    reason = next(iter(reasons)) if len(reasons) == 1 else " | ".join(
        f"{interval}: {row['reason']}" for interval, row in results.items())
    return dict(status=REFUTED, reason=reason, ranges=results)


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
    jl1966_model.joint_key = decision
    signal.signal(signal.SIGPROF, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_PROF, 0)
    emit(dict(ready=True, private_vm=private_vm, cpu_total=process_time(),
              cpu_limit=list(resource.getrlimit(resource.RLIMIT_CPU))))
    for line in sys.stdin:
        started = process_time()
        signal.setitimer(signal.ITIMER_PROF, CAP)
        case = json.loads(line)
        variant = case.pop("variant")
        result = evaluate(case, variant)
        used = process_time()
        signal.setitimer(signal.ITIMER_PROF, 0)
        emit(dict(result, cpu_s=used - started, cpu_total=used))


if __name__ == "__main__":
    main()
