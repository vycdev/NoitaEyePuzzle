"""Guarded archived and fresh W4 readers sharing the frozen prefix solver."""

from collections import Counter
from contextlib import ExitStack
import os
from pathlib import Path
import signal
from time import process_time
from unittest.mock import patch

from ft1578_runtime import awake, read, write
from ls1812_windows import clause, rare_rows, trace


def search(case, root, first, manifest, end, timer, output, native):
    from ch1704_solver import make_gates, with_deadline
    from cw1656_worker import timed_solver
    from eh1708_solver import row_mask
    from rr1702_solver import BranchTimeout
    from sc1409_replay_sat import TRUE
    from sp1710_search import PrefixReplay, RepairPuzzle, checked, initial_cores
    from wt1694_solver import solver_for
    import wr1784_repair

    start = process_time()
    budget = manifest["reader_cpu"]
    guess = first["guess"]
    margins = first["margins"]
    rare = rare_rows(case)
    common = set(range(case.a)) - rare - case.moves.keys()
    active = set(common)
    data = case.packet() | {"sites": list(case.readers)}
    state = dict(status="SEARCHING", key=None, rare=sorted(rare), common=sorted(common),
                 released=[], cuts=0, prefix_failures=0, suffix_windows=0, candidates=0,
                 windows_by_message={}, forced_hidden_rare={}, rare_arcs_in_windows=[],
                 method="sparse guarded glyph routes", baseline=None)
    added = set()
    locations, rare_counts = Counter(), Counter()
    rare_in_cuts = set()
    heartbeat = 0
    last_candidate = guess

    def save():
        nonlocal heartbeat
        heartbeat = awake()
        state.update(cpu_seconds=round(process_time() - start, 6),
                     windows_by_message=dict(locations), forced_hidden_rare=dict(rare_counts),
                     rare_arcs_in_windows=sorted(rare_in_cuts))
        write(output.with_suffix(".candidate.json"), last_candidate)
        write(output, state)

    def learn(pool, key):
        nonlocal last_candidate
        last_candidate = key
        texts, windows = trace(data, key)
        for text, known in zip(texts, case.crib, strict=True):
            rare_counts.update(x for x, supplied in zip(text, known) if supplied is None and x in rare)
        for window in windows:
            literals = clause(pool, window)
            if TRUE in literals or literals in added:
                continue
            added.add(literals)
            pool.formula.add(*literals)
            state["cuts"] += 1
            if case.crib[window.message][window.end] is None:
                state["suffix_windows"] += 1
                locations[window.message] += 1
                rare_in_cuts.update(window.rows() & rare)
            else:
                state["prefix_failures"] += 1
        return texts, windows

    def release(core, reason):
        row = min(core, key=lambda x: (margins[x], x))
        active.remove(row)
        state["released"].append(dict(row=row, reason=reason, core=sorted(core),
                                      windows=state["suffix_windows"]))
        save()

    def finish(key, texts, status):
        state["status"] = status
        if key is not None:
            state["key"] = key | {"plaintext": texts}
            state["replay"] = checked(case, state["key"])
            state["rows_freed"] = [x for x in sorted(common) if key["T"][x] != guess["T"][x]]
        save()

    save()
    if not root["root_consistent"]:
        return finish(None, None, "PROVED_KEYLESS")
    # Keep an initial frozen compatibility pass. Its entire cost is charged
    # to the same reader clock. The sparse arm gets the remaining allowance.
    baseline = output.with_suffix(".baseline.json")
    baseline_end = min(end, awake() + min(340, budget * .25))
    baseline_manifest = manifest | {"pair_cpu": min(260, budget * .2)}
    try:
        wr1784_repair.search(case, root, first, baseline_manifest, baseline_end, timer, baseline, native)
    except BranchTimeout:
        pass
    old = read(baseline) or {}
    fallback = read(baseline.with_suffix(".fallback.json")) or {}
    if fallback.get("status") in {"LEGAL_KEY", "PROVED_KEYLESS"}:
        old = fallback
    state["baseline"] = dict(status=old.get("status", "TIME_CAP"),
                             cpu_seconds=round(process_time() - start, 6))
    if old.get("key"):
        return finish(old["key"], old["key"]["plaintext"], "LEGAL_KEY")
    if old.get("status") == "PROVED_KEYLESS":
        return finish(None, None, "PROVED_KEYLESS")
    save()

    try:
        with ExitStack() as stack:
            initial = RepairPuzzle(stack, case, root, guess, end, native)
            cores = initial_cores(initial)
            if any(not core for core in cores):
                return finish(None, None, "PROVED_KEYLESS")
            common_cores = {core for core in cores if core <= common}
            while conflicts := [core for core in common_cores if core <= active]:
                release(min(conflicts, key=lambda core: (len(core), row_mask(core))), "prefix-route")

            solver = stack.enter_context(solver_for("compact"))
            encoded = with_deadline(end, lambda: PrefixReplay(solver, case, root, guess))
            pool = encoded.pool
            if pool.names is None:
                return finish(None, None, "PROVED_KEYLESS")
            solver.attach(pool)
            gates = make_gates(pool, sorted(common), guess["T"])
            by_gate = {gate: x for x, gate in gates.items()}
            for core in common_cores:
                pool.formula.add(*(-gates[x] for x in sorted(core)))
            learn(pool, guess)
            deadline, timed_out = stack.enter_context(timed_solver(solver, timer))
            scope_started = process_time()
            while awake() < end and process_time() - start < budget - 10:
                deadline(end)
                solver.conf_budget(900)
                solver.dec_budget(max(16000, 2 * pool.formula.variables))
                answer = solver.solve_limited(assumptions=[gates[x] for x in sorted(active)])
                if timed_out():
                    break
                if answer is False:
                    core = {by_gate[lit] for lit in solver.get_core() or []}
                    if not core:
                        return finish(None, None, "PROVED_KEYLESS")
                    release(core, "sat-window-conflict")
                    scope_started = process_time()
                elif answer is True:
                    state["candidates"] += 1
                    key, _ = pool.candidate(encoded.values)
                    before = state["cuts"]
                    texts, windows = learn(pool, key)
                    if not windows:
                        return finish(key, texts, "LEGAL_KEY")
                    assert state["cuts"] > before, "Rejected SAT key is not cut by its window"
                elif active and process_time() - scope_started >= 55:
                    # A time slice is permission to broaden the next query,
                    # never an UNSAT claim about the old scope.
                    release(active, "slice-broadening")
                    scope_started = process_time()
                if awake() - heartbeat > 10:
                    state["sat"] = solver.accum_stats()
                    save()
    except BranchTimeout:
        pass
    finish(None, None, "TIME_CAP")


def worker(limit, packet, domains, proposal, sources, output, horizon, parent):
    from fm1577_worker import limit_reads
    from ls1812_run import WORK
    from lw1780_layout import install
    from rr1702_solver import timed_out
    from sh1723_guarded_worker import check_limit
    from wt1694_solver import limit_search_reads, stock
    import ch1704_native
    import sh1723_read_compat
    import wr1784_rule as rule

    assert os.getppid() == int(parent)
    check_limit(limit)
    install()
    sh1723_read_compat.install()
    signal.signal(signal.SIGALRM, timed_out)
    packet, domains, proposal, sources, output = map(Path, (packet, domains, proposal, sources, output))
    native_library = WORK / "assets/sound-root.dylib"
    timer = WORK / "assets/deadline.dylib"
    manifest = read(sources)
    baseline = output.with_suffix(".baseline.json")
    outputs = (output, output.with_suffix(".candidate.json"), baseline,
               baseline.with_suffix(".fallback.json"))
    with rule.exact(), patch.object(ch1704_native, "NATIVE_LIBRARY", native_library):
        native = ch1704_native.NativeRoot(output.with_suffix(".native"))
        allowed = [packet, domains, proposal, sources, timer, *native.files,
                   Path(str(native.response) + ".tmp"), *map(Path, manifest["menus"]),
                   *outputs, *(p.with_suffix(".json.tmp") for p in outputs)]
        limit_search_reads(allowed)
        limit_reads(allowed)
        search(stock.load_case(packet), read(domains), read(proposal), manifest,
               float(horizon) - 1.5, timer, output, native)
