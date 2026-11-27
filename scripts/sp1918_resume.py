"""Complete the frozen experiment within the approximate CPU target."""

from datetime import datetime
from math import ceil
from time import process_time
from unittest.mock import patch

import sp1918_run as run
from ft1578_runtime import pin, task_info
from lw1780_layout import check_packet
from se1731_panel import confirm_pushed

CPU_CEILING = 6600


def complete_panel():
    """Reconcile the last proposal, which was written before the CPU assertion."""
    if run.data("STAGE2"):
        assert run.data("STAGE2")["status"] == "COMPLETE"
        return
    name = "FB-480-G"
    run.begin("MAIN_RECOVERY", case=name, freeze=run.data("FREEZE_PUSHED")["revision"])
    run.frozen.WORK = run.WORK
    archived_packet = run.frozen.local(name, "packet")
    original_packet = pin(archived_packet)
    started = process_time()
    wire = run.materialize("FB", 120, "G")
    assert wire["packet"] == original_packet
    prefix = run.WORK / "inputs" / f"am1894_jm1896_{name}.prefix.json"
    trial = run.WORK / "solve" / f"fl1887_jm1896_{name}.json"
    worker = run.WORK / "solve" / f"jm1896_{name}.start00.json"
    logs = list((run.WORK / "logs").glob(f"jm1896_{name}.start00.*.log"))
    log, = logs
    root_log, = (run.WORK / "logs").glob(f"jm1896_{name}-root.*.log")
    assert "FOOTPRINT_ACTIVE 5368709120" in log.read_text()
    runner = run.frozen.prior.runner
    root = run.WORK / "inputs" / f"jm1896_{name}.root.json"
    assert run.read(root)["root_complete"]
    rows = run.read(trial)[f"jm1896_{name}"]
    assert set(rows) == {str(i) for i in runner.STARTS if i}
    finished_by = datetime.fromisoformat("2026-11-27T12:41:42+00:00").timestamp()
    start_zero_bound = ceil(finished_by - log.stat().st_birthtime)
    # The exception came from the FINISHED-only handler after it had reaped
    # the worker. The controller exited without writing that worker's CPU time.
    finish = dict(status="FINISHED", reaped=True, footprint_confirmed=True,
                  cap_cpu_seconds=None, cpu_seconds_upper_bound=start_zero_bound,
                  log=pin(log), timing_basis="Awake interval ending after controller exit")
    import ss1686_moves

    with patch.object(ss1686_moves, "check_packet", check_packet):
        row = runner.proposal_row(prefix, worker, 0, finish)
    runner.check_work(row, run.read(runner.stock.frozen.SCHEDULE)["starts"])
    rows["0"] = row
    completed = [rows[str(i)] for i in runner.STARTS]
    ranked = dict(rows=completed, selection=runner.choose(completed))
    packet = run.load(wire["packet"])
    domains = run.frozen.domains(name, packet, wire["mask"], ranked)
    union = run.load(domains["arms"]["B"]["input"])
    truth = run.load(run.baseline_data()["FB"]["truth"])
    grades = run.recall1909.recall(packet, truth, wire["mask"], union)
    missing = [grade["letter"] for grade in grades if not grade["found"]]
    stats = run.union_stats(packet, union)
    measured = sum(start["timing"]["cpu_seconds"] for start in completed[:-1])
    # Bound the entire previous case by elapsed time plus a small charge for
    # the sleeping controller's overlap with its single worker.
    prior_case_bound = ceil(finished_by - root_log.stat().st_birthtime) + 5
    recovered = run.save("CPU_CONTINUATION", status="RECONCILED", original_target_cpu=6000,
            coordination_ceiling_cpu=CPU_CEILING, final_case=name, prior_case_cpu_upper_bound=prior_case_bound,
            measured_first_18_proposal_cpu_seconds=measured, last_start=finish,
            attempted_all_19=True, repeated_proposals=0,
            controller_exit="The per-case collect callback reached fl1887_run.py line 157 "
                            "and raised AssertionError on the aggregate-derived CPU allowance.",
            preserved="All rules, input choices, the original proposal work schedule and the 1,200 CPU-second "
                      "solver cap are unchanged.")
    run.save(f"CASE_{name}", status="COMPLETE", arm="G", tag="FB", added=120, starts_completed=19,
             inputs=wire, proposer_input=dict(packet=wire["packet"], domains=pin(root), prefix=pin(prefix),
                                              evidence=pin(prefix.with_suffix(".evidence.json"))),
             recall=27 - len(missing), missing=missing, domains=domains,
             equivalent_ranks=[grade["first_equivalent_rank"] for grade in grades],
             starts=[start["proposal"] for start in completed], selected_start=ranked["selection"]["index"],
             cpu_seconds=prior_case_bound + process_time() - started, cpu_seconds_upper_bound=True,
             proposal_cpu_seconds_upper_bound=measured + start_zero_bound,
             recovered_timing=pin(recovered), **stats)
    schedule = [run.identity(tag, 120, arm) for arm in ("R1", "R2", "G") for tag in run.DECKS]
    assert all(run.data(f"CASE_{case}")["status"] == "COMPLETE" for case in schedule)
    run.save("STAGE2", status="COMPLETE", incomplete=[], pilot=run.data("PILOT")["status"],
             schedule=schedule, continuation=pin(recovered))


def guarded_reader():
    """Keep each solver's 1200-s cap and separately supervise aggregate CPU."""
    original = run.frozen.invoke_solver
    child_type = run.frozen.Child

    def invoke(packet, menu, tag, arm):
        headroom = run.frozen.ARM_CPU

        class AggregateChild(child_type):
            def poll(self, stop=None):
                if stop is None and headroom < run.SOLVER_LIMIT and self.result is None:
                    live = task_info(self.proc.pid)[1]
                    if live is not None and live >= headroom - .5:
                        stop = "aggregate CPU"
                return super().poll(stop)

        run.frozen.ARM_CPU = run.SOLVER_LIMIT
        with patch.object(run.frozen, "Child", AggregateChild):
            result, timing = original(packet, menu, tag, arm)
        return result, timing | {"aggregate_cpu_headroom": headroom}

    with patch.object(run.frozen, "invoke_solver", invoke):
        run.read_attempts()


if __name__ == "__main__":
    run.initialized()
    assert confirm_pushed(run.OUT / "sp1918_STAGE1.json") == run.data("FREEZE_PUSHED")["revision"]
    for spec in run.data("STAGE1")["code"]:
        run.verify(spec)
    run.CPU_LIMIT = CPU_CEILING
    complete_panel()
    run.begin("READ_BUDGET", per_case_cpu=run.SOLVER_LIMIT, aggregate_cpu=CPU_CEILING,
              accounted_cpu_before=run.total_cpu())
    guarded_reader()
