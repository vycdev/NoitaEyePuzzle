"""Replay step 1637 with a fresh process for each proof stream."""

from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

import unequalfork83_1637 as research


NATIVE_SOLVE = research.solve_sat
WRITE = research.write


def fresh_proof(clauses, trace=False):
    if not trace:
        return NATIVE_SOLVE(clauses)
    research.check_clock()
    limit = research.DEADLINE - research.uptime()
    command = [sys.executable, str(Path(__file__).resolve()), "--trace-child"]
    payload = json.dumps([research.DEADLINE, clauses], separators=(",", ":")).encode()
    try:
        completed = subprocess.run(command, input=payload, capture_output=True, timeout=limit)
    except subprocess.TimeoutExpired as exc:
        raise research.Unresolved("Measured awake proof process allowance exhausted") from exc
    research.check_clock()
    if completed.returncode == 2:
        raise research.Unresolved(completed.stdout.decode().strip())
    completed.check_returncode()
    return json.loads(completed.stdout)


def proof_child():
    research.DEADLINE, clauses = json.load(sys.stdin)
    try:
        result = NATIVE_SOLVE(clauses, trace=True)
    except research.Unresolved as exc:
        print(exc)
        return 2
    json.dump(result, sys.stdout, separators=(",", ":"))
    return 0


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def write_with_child_cpu(name, value):
    if "worker_cpu_seconds" in value:
        value["proof_child_cpu_seconds"] = round(child_cpu(), 6)
        value["worker_cpu_seconds"] = round(value["worker_cpu_seconds"] + value["proof_child_cpu_seconds"], 6)
    WRITE(name, value)


def transport_precheck():
    before = research.start_stage("trace_transport")
    cpu = time.process_time()
    formula = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
    checks = [research.certify(formula) for _ in range(16)]
    assert checks[0]["additions"] > 1 and all(row == checks[0] for row in checks)
    after = research.clock()
    write_with_child_cpu("trace_transport", dict(
        before=before, after=after, status="complete",
        elapsed_awake_seconds=round(after["awake_seconds"] - before["awake_seconds"], 6),
        worker_cpu_seconds=round(time.process_time()-cpu, 6), verified_nonunit_traces=len(checks),
        certificate=checks[0], adapter=research.source.pin(Path(__file__).resolve()),
        change="Fresh process only for proof traces. Search, limits and independent proof check are unchanged."))
    print("proof transport precheck complete")
    return 0


def main():
    if sys.argv[1:] == ["--trace-child"]:
        return proof_child()
    research.SOLVE_STAGES = ("pilot_initial", "trace_transport", *research.SOLVE_STAGES)
    research.solve_sat = fresh_proof
    research.write = write_with_child_cpu
    if sys.argv[1:] == ["trace_transport"]:
        return transport_precheck()
    assert research.receipt("trace_transport")["adapter"] == research.source.pin(Path(__file__).resolve())
    return research.main()


if __name__ == "__main__":
    raise SystemExit(main())
