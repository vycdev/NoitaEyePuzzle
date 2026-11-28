"""Try pinned Separator sizes in increasing cost order with a durable slice journal."""
from itertools import count
import math
from pathlib import Path
import signal
from statistics import median
import sys

from ft1578_runtime import environment, interruptible, pin, read, verify, write
from jc1962_cases import replay
from jl1966_cases import at_zero
import wf1995_run as run


VERSION = "mr1995-v1"
FIRST_SLICE_CPU = 4
TERMINAL = {"KEYLESS", "EXHAUSTED"}


def next_slice(events, sizes, first=FIRST_SLICE_CPU):
    if any(row["status"] == "KEY" for row in events):
        return None
    exhausted = {row["m"] for row in events if row["status"] in TERMINAL}
    if exhausted == set(sizes):
        return None
    tried = {(row["round"], row["m"]) for row in events}
    for epoch in count():
        for m in sizes:
            if m not in exhausted and (epoch, m) not in tried:
                return dict(round=epoch, m=m, cpu_ceiling=first << epoch)


def ordered_sizes(plan):
    prices = read(run.ROOT / plan["archived_costs"]["path"])["fixed_sizes"]
    rows = sorted((row["key_bits"], row["m"]) for row in prices if row["m"] in plan["sizes"])
    assert {m for _, m in rows} == set(plan["sizes"])
    return [m for _, m in rows]


def journal(path, identity):
    path.parent.mkdir(parents=True, exist_ok=True)
    state = read(path) or dict(identity=identity, events=[])
    assert state["identity"] == identity
    return state


def charged_cpu(state):
    return state.get("interrupted_cpu_ceiling", 0) + sum(
        row["process"].get("process_cpu_seconds", 0) for row in state["events"])


def open_case(path, source, sizes, cap):
    state = journal(path, dict(packet=pin(source), sizes=sizes, case_cpu_ceiling=cap))
    reservation = state.pop("inflight", None)
    if reservation is not None:
        # An interrupted launcher cannot report its consumed CPU on resume.
        state["interrupted_cpu_ceiling"] = state.get("interrupted_cpu_ceiling", 0) + reservation["cpu"]
        write(path, state)
    return state


def reserve(path, source, state):
    job = next_slice(state["events"], state["identity"]["sizes"])
    remaining = state["identity"]["case_cpu_ceiling"] - charged_cpu(state)
    if job is None or remaining < 1 or any(row["status"] == "ERROR" for row in state["events"]):
        return None
    cap = min(job["cpu_ceiling"], math.floor(remaining))
    attempt = state.get("attempts", 0)
    target = run.packet(path.parent / f"slice-{attempt:05}" / "input.json", source, [job["m"]] * 2)
    state["attempts"] = attempt + 1
    state["inflight"] = dict(job=job, cpu=cap)
    write(path, state)
    return target, cap


def record(path, state, target, process):
    reservation = state.pop("inflight")
    job, cap = reservation["job"], reservation["cpu"]
    progress = read(target.with_name("status.json")) or {}
    witness_path = target.with_name("witnesses.json")
    witnesses = read(witness_path) or []
    first = read(target.with_name("first_key_cpu.json")) if witnesses else None
    code = process.get("returncode")
    timed_out = (code in (-signal.SIGPROF, -signal.SIGXCPU) or
                 (code == -signal.SIGKILL and process.get("process_cpu_seconds", 0) >= cap))
    status = "ERROR"
    if witnesses:
        assert len(witnesses) == 1 and first is not None
        replay(dict(at_zero(read(target)), width=job["m"]), witnesses[0])
        if first <= cap and not process.get("watchdog") and (code == 0 or timed_out):
            status = "KEY"
    elif not process.get("watchdog"):
        if code == 0 and progress.get("status") == "KEYLESS":
            status = "KEYLESS"
        elif timed_out:
            status = "CAPPED"
    state["events"].append(dict(job, status=status, allotted_cpu_seconds=cap, process=process,
                                witness=pin(witness_path) if witnesses else None,
                                input=pin(target), first_key_cpu_seconds=first))
    write(path, state)


def solve_cases(sources, sizes, cap, deadline, directory):
    """Resume from completed slices. Retry capped arms from scratch with a doubled limit."""
    run.guard.launch = run.launch
    cases = {}
    for tag, source in sources.items():
        path = directory / tag / "journal.json"
        cases[tag] = path, source, open_case(path, source, sizes, cap)
    while run.awake() < deadline:
        pending = {}
        for tag, (path, source, state) in cases.items():
            work = reserve(path, source, state)
            if work:
                pending[tag] = work
            if len(pending) == 2:
                break
        if not pending:
            break
        raw = run.guard.run_batch([
            (tag, ("ws1993", target), target.with_name("worker.log"), limit)
            for tag, (target, limit) in pending.items()
        ], deadline)
        for tag, (target, _) in pending.items():
            path, _, state = cases[tag]
            record(path, state, target, raw[tag])
    reports = {}
    for tag, (path, source, state) in cases.items():
        events = state["events"]
        last = events[-1] if events else {}
        witness = last.get("witness")
        verdict = last.get("status")
        if verdict not in ("KEY", "ERROR"):
            if next_slice(events, sizes) is None:
                verdict = "KEYLESS"
            else:
                verdict = "AWAKE_LIMIT" if run.awake() >= deadline else "CAPPED"
        reports[tag] = dict(status=verdict, journal=pin(path) if path.exists() else None,
                            slices=len(events), input=pin(source), witnesses=witness,
                            witness_count=int(witness is not None),
                            reencrypted_messages=len(read(source)["ciphertext"]) if witness else 0,
                            first_key_cpu_seconds=(charged_cpu(state) - last["process"]["process_cpu_seconds"]
                                                   + last["first_key_cpu_seconds"] if witness else None),
                            recovered_m=last["m"] if witness else None,
                            process=dict(process_cpu_seconds=charged_cpu(state)))
    return reports


def project():
    from wf1995_oracle import audit

    end = run.stage("STAGE2A")
    protocol, freeze_commit = run.protocol()
    diagnostic = run.read(run.OUT / "STAGE1.json")
    assert diagnostic["branch"] == "A"
    sizes = ordered_sizes(protocol)
    config = dict(version=VERSION, ordered_sizes=sizes, first_slice_cpu_seconds=FIRST_SLICE_CPU,
                  retry="Restart capped arms with double the CPU ceiling, in the same size order.",
                  resume="Journal completed slices. Conservatively debit an unreported reservation on restart.",
                  sources=[pin(Path(__file__)), pin(run.ROOT / "scripts/wf1995_oracle.py")],
                  parent_freeze_commit=freeze_commit)
    version_path = run.OUT / "PORTFOLIO_FREEZE.json"
    write(version_path, config)
    oracle_path = run.OUT / "ORACLE.json"
    audit(oracle_path, end)
    control = protocol["stage2A"]
    times = [row["first_key_cpu_seconds"] for row in diagnostic["cases"].values() if row.get("read")]
    estimate = len(sizes) * median(times) * 2
    pass_projection = estimate <= control["projection_limit_cpu_seconds"]
    run.checkpoint("STAGE2A", "READY_FOR_FRESH" if pass_projection else "PROJECTION_FAIL",
                   size_count=len(sizes), read_cpu_seconds=sorted(times),
                   median_read_cpu_seconds=median(times), projected_cpu_seconds=estimate,
                   limit_cpu_seconds=control["projection_limit_cpu_seconds"],
                   portfolio=pin(version_path), oracle=pin(oracle_path), fresh_attempts=0)


def fresh():
    end = run.stage("STAGE2A_FRESH")
    plan, revision = run.protocol()
    gate = read(run.OUT / "STAGE2A.json")
    assert gate["status"] == "READY_FOR_FRESH"
    for spec in (gate["portfolio"], gate["oracle"]):
        verify(spec)
        run.wide.require_pushed(run.ROOT / spec["path"])
    config = read(run.ROOT / gate["portfolio"]["path"])
    for spec in config["sources"]:
        verify(spec)
    draws, paths, evaluator, records, seed_commit = run.fresh_inputs(plan, revision, "A")
    cap = plan["stage2A"]["cap_cpu_seconds"]
    rows = solve_cases({tag: paths[tag] for tag in run.panel_jobs(draws)}, config["ordered_sizes"],
                       cap, end, run.WORK / "portfolio" / "fresh")
    run.seal("STAGE2A_FRESH", rows)
    run.grade(rows, draws, evaluator)
    for tag in draws:
        m = rows[tag]["recovered_m"]
        rows[tag].update(planted_m=records[tag]["m"], m_matches=(m == records[tag]["m"] if m else None))
    controls = run.control_summary(rows, draws)
    reads = sum(rows[tag]["read"] for tag in draws)
    complete = all(row["status"] in run.DONE for row in rows.values())
    passed = complete and not controls["keys"] and reads >= plan["stage2A"]["gate_min_reads"]
    run.checkpoint("STAGE2A_FRESH", "PASS" if passed else ("GATE_FAIL" if complete else "INCOMPLETE"),
                   cases=rows, plants=records, reads=reads, seed_commit=seed_commit, controls=controls)


if __name__ == "__main__":
    environment(run.WORK / "tmp")
    interruptible()
    {"project": project, "fresh": fresh}[sys.argv[1]]()
