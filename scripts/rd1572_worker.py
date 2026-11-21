"""Build the frozen synthetic puzzle formula and audit supplied witnesses."""
from pathlib import Path
from time import process_time
from unittest.mock import patch
import sys

from rd1572_runtime import ROOT, WORK, awake

import kn25_1493_eager as eager
from cl1466_engine import load_case
from ct1544_worker import ClauseDigest
from ds1484_packets import replay
from kn25_1493_checks import assumptions, extract
from nm1399_run import physical
from pysat.solvers import Cadical300
from sc1409_replay_io import read, write
from sc1409_replay_sat import FALSE
from sc1409_sat import SEED


def local_case(path):
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def build(base, solver, case, root, arm, domain):
    model = base(solver, case, root, arm)
    if domain is not None:
        from rd1572_domains import add_domains
        add_domains(model, domain)
    return model


def count(packet, root_path, output, domain="-"):
    case, root = local_case(packet), read(root_path)
    sink = ClauseDigest()
    encoding = build(eager.build, sink, case, root, "E+P", None if domain == "-" else read(domain))
    write(output, dict(cnf=encoding.formula.counts(), families=encoding.formula.family_counts(),
                       topology=dict(encoding.topology), ordered_clause_sha256=sink.digest()))


def keyed(packet, root_path, answer, output, domain="-"):
    case, root, truth = local_case(packet), read(root_path), read(answer)
    total = len(replay(case.packet(), truth))
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(eager.build, solver, case, root, "E+P", None if domain == "-" else read(domain))
        given = assumptions(model, truth)
        assert FALSE not in given
        assert solver.solve(assumptions=given)
        key, _ = extract(model, solver, "eager")
        assert key == truth
        write(output, dict(status="SAT", exact_messages=len(case.ciphertext), characters=total,
                           cnf=model.formula.counts(), sat=solver.accum_stats()))


def solve(packet, root_path, output, stop, invoked, limit, domain="-"):
    started = awake()
    inputs = {Path(p).resolve() for p in (packet, root_path, output, output + ".tmp")}
    if domain != "-":
        inputs.add(Path(domain).resolve())
    assert all(path.is_relative_to(WORK) for path in inputs)

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(ROOT / "generated") and not (
                path in inputs or path.is_relative_to(WORK / "assets")
            ):
                raise PermissionError(f"Solver opened unexported data: {path}")

    sys.addaudithook(guard)
    case, root = local_case(packet), read(root_path)
    domains = None if domain == "-" else read(domain)
    if domains is not None and domains["status"] == "OK":
        excluded = Path(domains["excluded_file"]).resolve()
        assert excluded.is_relative_to(WORK / "runs")
        inputs.add(excluded)
    original_build, original_write = eager.build, eager.write
    first_cpu = None

    def metered(path, snapshot):
        nonlocal first_cpu
        if snapshot["certificates"] and first_cpu is None:
            first_cpu = process_time()
        snapshot["first_certificate_cpu_seconds"] = first_cpu
        original_write(path, snapshot)

    def builder(solver, case, root, arm):
        return build(original_build, solver, case, root, arm, domains)

    with patch.object(eager, "build", builder), patch.object(eager, "write", metered):
        eager.solve(case, root, Path(output), float(stop), int(limit), started, float(invoked), "E+P")


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"count": count, "keyed": keyed, "solve": solve}[action](*args)
