"""Build fixed-order W4 menus with a durable CPU receipt even when a start caps."""

from time import sleep
from unittest.mock import patch

from ft1578_runtime import awake, pin, read, task_info, verify, write
from sb1938_run import (
    OLD, OLD_WORK, P18, P19, PROPOSAL_CPU, RESERVE, WORK, checkpoint, joint,
    receipt, remaining, runner,
)
from se1731_panel import checked

REHEARSAL = ("R1", "R2", "R1-shuffle")
SCHEDULE = runner.stock.frozen.SCHEDULE


def archive_inputs():
    packets = read(OLD / "REHEARSAL_PACKETS.json")
    state_path = OLD_WORK / "solve/fl1887_rehearsal.json"
    state = read(state_path)
    roots = {}
    for case in REHEARSAL:
        spec = packets["packets"][case]
        verify(spec["packet"])
        verify(spec["mask"])
        entry = read(OLD / f"ROOT_{case}.json")["entry"]
        assert entry["packet"] == spec["packet"]
        for name in ("packet", "domains", "prefix", "evidence"):
            verify(entry[name])
        roots[case] = entry
        expected = P19 if case.endswith("-shuffle") else P18
        assert set(map(int, state[case])) == set(expected)
        old_menu = read(OLD / f"MENU_{case}.json")
        assert old_menu["starts_metrics"] == [{key: state[case][str(i)][key]
                                                for key in ("index", "hits", "loss")}
                                               for i in expected]
        for i in expected:
            row = state[case][str(i)]
            verify(row["proposal"])
            verify(row["soft"])
            assert row["timing"]["status"] == "FINISHED"
    verify(packets["answer"])
    return dict(packets=packets["packets"], evaluator=packets["answer"],
                roots=roots, saved_starts=pin(state_path))


def capture_root(case, spec):
    path = receipt(f"ROOT_{case}")
    prior = read(path)
    if prior:
        return prior.get("entry"), prior["status"], prior["timing"]
    runtime = joint.prior.runtime
    recorded = None

    def wait(job):
        nonlocal recorded
        try:
            while (recorded := job.poll()) is None:
                sleep(.5)
        finally:
            if job.child.returncode is None:
                recorded = job.poll(True)
            if recorded is not None:
                write(WORK / "solve" / f"{case}.root-timing.json", recorded)
        runtime.good_worker(recorded)
        if recorded["status"] != "FINISHED":
            raise TimeoutError(recorded["status"])
        return recorded

    with patch.object(runtime, "wait", wait):
        try:
            entry = joint.prior.prepare(case, spec)
        except TimeoutError:
            if recorded is None:
                recorded = dict(status="SESSION_LIMIT", cpu_seconds=0, launched=False)
            checkpoint(f"ROOT_{case}", recorded["status"], timing=recorded, entry=None)
            return None, recorded["status"], recorded
    checkpoint(f"ROOT_{case}", "COMPLETE", timing=recorded, entry=entry)
    return entry, "COMPLETE", recorded


def build_starts(entries, order, batch, archived=None):
    """Use the inherited launch order, seeds, work-count checks and start-18 inputs."""
    state_path = WORK / "solve" / f"sb1938_{batch}.json"
    timing_path = WORK / "solve" / f"sb1938_{batch}_attempts.json"
    state = read(state_path)
    if state is None:
        state = archived or {case: {} for case in entries}
        write(state_path, state)
    history = read(timing_path)
    if history is None:
        history = {case: {str(i): row["timing"] | {"reused": True}
                          for i, row in state[case].items()} for case in entries}
        write(timing_path, history)

    schedule = read(SCHEDULE)["starts"]
    statuses = {case: "COMPLETE" for case in entries}
    spent = {case: sum(t["cpu_seconds"] for t in rows.values()) for case, rows in history.items()}
    for case, rows in history.items():
        for i, timing in rows.items():
            if i in state[case]:
                continue
            if timing["status"] != "FINISHED":
                statuses[case] = timing["status"]
                break
            # A completed start can be parsed after an interrupted controller.
            output = checked(timing["output"])
            row = runner.proposal_row(checked(entries[case]["prefix"]), output, int(i), timing)
            if output.with_suffix(".trace.json").is_file():
                row["trace"] = pin(output.with_suffix(".trace.json"))
            runner.check_work(row, schedule)
            state[case][i] = row
    write(state_path, state)

    for index in order:
        pending = {}
        for case, entry in entries.items():
            if statuses[case] != "COMPLETE" or str(index) in state[case]:
                continue
            if remaining() <= RESERVE:
                statuses[case] = "SESSION_LIMIT"
                continue
            if spent[case] >= PROPOSAL_CPU:
                statuses[case] = "PROPOSAL_CPU_CAP"
                continue
            output = WORK / "solve" / f"{case}.start{index:02}.json"
            base = ()
            if index == 18:
                start = state[case]["17"]
                base = checked(start["proposal"]), checked(start["soft"])
            args = checked(entry["prefix"]), checked(entry["domains"]), output, index, *base
            pending[case] = (output, args)

        live = {}

        def record(case, output, timing, stopped_for_cpu=False):
            spent[case] += timing["cpu_seconds"]
            if (spent[case] > PROPOSAL_CPU or timing["status"] == "CPU_CAP"
                    or (stopped_for_cpu and timing["status"] == "SESSION_LIMIT")):
                timing = timing | {"status": "PROPOSAL_CPU_CAP"}
            if timing["status"] == "FINISHED":
                timing = timing | {"output": pin(output)}
            history[case][str(index)] = timing | {"reused": False}
            write(timing_path, history)
            print(case, "start", index, timing["status"], timing["cpu_seconds"], flush=True)
            if timing["status"] != "FINISHED":
                statuses[case] = timing["status"]
                return
            row = runner.proposal_row(checked(entries[case]["prefix"]), output, index, timing)
            if output.with_suffix(".trace.json").is_file():
                row["trace"] = pin(output.with_suffix(".trace.json"))
            runner.check_work(row, schedule)
            state[case][str(index)] = row
            write(state_path, state)

        # A batch contains at most two cases, each with one live proposal.
        assert len(pending) <= 2
        try:
            for case, (output, args) in pending.items():
                live[case] = runner.worker(output.stem, "proposal", None, args), output
            while live:
                for case, (job, output) in list(live.items()):
                    cpu = task_info(job.child.pid)[1]
                    at_cpu_cap = cpu is not None and spent[case] + cpu >= PROPOSAL_CPU - 1
                    timing = job.poll(at_cpu_cap)
                    if timing is not None:
                        del live[case]
                        record(case, output, timing, at_cpu_cap)
                if live:
                    sleep(.5)
        finally:
            for case, (job, output) in live.items():
                record(case, output, job.poll(True))
    return {case: dict(rows=state[case], timings=history[case], status=statuses[case])
            for case in entries}


def assemble(case, label, spec, starts, order, root_timing):
    rows = [starts["rows"][str(i)] for i in order if str(i) in starts["rows"]]
    timings = [starts["timings"][str(i)] | {"index": i}
               for i in order if str(i) in starts["timings"]]
    selected = runner.choose(rows) if rows else None
    choices = joint.domains(label, read(checked(spec["packet"])),
                            read(checked(spec["mask"]))["mask"],
                            dict(rows=rows, selection=selected)) if rows else None
    status = "COMPLETE" if len(rows) == len(order) else starts["status"]
    assert status != "COMPLETE" or len(rows) == len(order)
    return checkpoint(f"MENU_{label}", status, case=case, order=order, starts=len(rows),
                      proposed_starts=[{k: row[k] for k in ("index", "hits", "loss")} for row in rows],
                      choices=choices, selected_index=selected["index"] if selected else None,
                      proposal_cpu_seconds=round(sum(x["cpu_seconds"] for x in timings), 6),
                      new_proposal_cpu_seconds=round(sum(x["cpu_seconds"] for x in timings
                                                        if not x["reused"]), 6),
                      root_cpu_seconds=root_timing["cpu_seconds"], timings=timings)


def rehearsal_menus(archive):
    original = read(checked(archive["saved_starts"]))
    proposals = build_starts({case: archive["roots"][case] for case in ("R1", "R2")}, P19,
                             "rehearsal", archived={case: original[case] for case in ("R1", "R2")})
    proposals["R1-shuffle"] = dict(rows=original["R1-shuffle"], status="COMPLETE",
                                   timings={i: row["timing"] | {"reused": True}
                                            for i, row in original["R1-shuffle"].items()})
    for case in REHEARSAL:
        for rule, order in (("P19", P19), ("P18", P18)):
            if rule == "P18" and case == "R1-shuffle":
                continue
            label = f"{case}-{rule}"
            if not receipt(f"MENU_{label}").exists():
                assemble(case, label, archive["packets"][case], proposals[case], order,
                         archive["roots"][case]["root_timing"])


def panel_menus(group, order):
    entries, timings, no_root = {}, {}, {}
    for case, spec in group.items():
        if receipt(f"MENU_{case}").exists():
            continue
        entry, status, timing = capture_root(case, spec)
        timings[case] = timing
        if entry is None:
            no_root[case] = dict(rows={}, timings={}, status=f"ROOT_{status}")
        else:
            entries[case] = entry
    result = build_starts(entries, order, next(iter(group))) if entries else {}
    for case, starts in (result | no_root).items():
        assemble(case, case, group[case], starts, order, timings[case])
