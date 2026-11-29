"""Overlap only scheduling of P26 once completed pilot cases settle its setting."""

from collections import deque
from pathlib import Path
import sys
import time

from ft1578_runtime import environment, pin, read
from tr2087_build import OUT, ROOT, WORK, begin, check, checkpoint, pushed_protocol
from tr2087_run import Run, SWEEP_CAP, SIGNAL_RULE, assess, cases, summarize

PILOT = WORK / "stage2" / "solver"


def freeze(end):
    prior = pushed_protocol("SWEEP_PROTOCOL", end)
    inputs = read(OUT / "STAGE2_INPUTS.json")["cases"]
    complete = {name: pin(PILOT / name / "COMPLETE.json") for name in inputs
                if (PILOT / name / "COMPLETE.json").is_file()}
    pending = sorted(set(inputs) - set(complete))
    assert len(complete) == 7 and len(pending) == 1
    rows = assess("STAGE2_EARLY", PILOT.parent, inputs, complete)
    reads = sum(r["read"] for r in rows.values())
    top3 = sum(r["true_site_rank"] is not None and r["true_site_rank"] <= 3 for r in rows.values())
    passed = reads >= 5 and top3 >= 6
    decision = checkpoint("STAGE2_EARLY", status="PASS_FIXED" if passed else "UNDECIDED",
                          reads=reads, in_top_three=top3, pending=pending, rows=rows,
                          rule="Only the seven sealed completed cases establish lower bounds. "
                               "The eighth case continues with its original cap and can only increase the counts.")
    if not passed:
        return
    checkpoint("GATE_PROTOCOL", status="FROZEN", gate="P26", second_site_withheld=True,
               cap_cpu_s=SWEEP_CAP, required_reads=3, rule=SIGNAL_RULE,
               scheduling="Only one P26 worker may run while the last pilot case is active. "
                          "Retains the same sweep, site setting, plant and null generation, caps and grade.",
               decision=decision["status"], pending_pilot=pending[0], pins=[
                   *prior["pins"], pin(OUT / "SWEEP_PROTOCOL.json"), pin(OUT / "STAGE2_EARLY.json"),
                   pin(OUT / "STAGE2_EARLY_SEAL.json"), pin(ROOT / "scripts/tr2087_schedule.py")])


def solve(directory, entries, end, pilot):
    pending = deque(entries)
    active = {}
    finished = {}
    try:
        while pending or active:
            for label, worker in list(active.items()):
                worker.poll()
                if worker.completed is None and worker.process is None:
                    worker.next_request(end)
                if worker.completed is not None:
                    finished[label] = pin(worker.folder / "COMPLETE.json")
                    del active[label]
            check(end)
            workers = 2 if pilot.is_file() else 1
            while pending and len(active) < workers:
                label = pending.popleft()
                worker = active[label] = Run(directory, label, entries[label], SWEEP_CAP)
                worker.next_request(end)
            if active:
                time.sleep(.2)
    finally:
        for worker in active.values():
            worker.terminate()
    return finished


def gate(end):
    protocol = pushed_protocol("GATE_PROTOCOL", end)
    assert protocol["second_site_withheld"] and protocol["decision"] == "PASS_FIXED"
    directory, entries = cases("STAGE3", True, end)
    pilot = PILOT / protocol["pending_pilot"] / "COMPLETE.json"
    results = solve(directory, entries, end, pilot)
    rows = assess("STAGE3", directory, entries, results)
    groups = {role: summarize([r for r in rows.values() if r["role"] == role])
              for role in sorted({r["role"] for r in rows.values()})}
    ranks = [r["true_site_rank"] for r in rows.values() if r["role"] == "plant"]
    clean = all(r.get("keyless", True) for r in rows.values())
    checkpoint("STAGE3", status="PASS" if groups["plant"]["reads"] >= 3 and clean else "FAIL",
               second_site_withheld=True, groups=groups, rows=rows, true_site_ranks=ranks,
               in_top_three=sum(rank is not None and rank <= 3 for rank in ranks), controls_keyless=clean)


if __name__ == "__main__":
    environment(WORK / "tmp")
    action, = sys.argv[1:]
    assert action in ("freeze", "gate")
    stage = "EARLY_GATE_PROTOCOL" if action == "freeze" else "STAGE3"
    try:
        end = begin(stage)
        (freeze if action == "freeze" else gate)(end)
    except Exception as exc:
        checkpoint(f"{stage}_INTERRUPTION", status="INTERRUPTED", error=repr(exc))
        raise
