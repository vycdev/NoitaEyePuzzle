"""Recover interrupted practice accounting and enforce the frozen Eye CPU ceiling."""
from pathlib import Path
import os
import shutil
import signal
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

import wl2011_run as frozen_run
from wl2011_engine import BOUNDS, branch, probes, second_check
from wl2011_model import Encoding
from wl2011_replay import verify
from wl2011_runtime import (
    CASES, EYE_CAP, EYE_WEAK_CAP, OUT, PREMISES, PROBE_CAP, ROOT,
    check_clock, check_disk, pin, read, receipt, write,
)


ORIGINAL_JOBS = frozen_run.run_jobs


def practice_accounting():
    """An OS stop is missing search evidence and cannot make a gate pass."""
    path = OUT / "STAGE2.json"
    summary = read(path)
    failed = {name: row for name, row in summary["jobs"].items() if "premises" not in row}
    if not failed:
        return
    assert not (OUT / "STAGE2_RAW.json").exists()
    shutil.copyfile(path, OUT / "STAGE2_RAW.json")
    known_replay = {}
    for name, row in failed.items():
        label = name.removeprefix("practice-").split("-", 1)[1]
        variant = name.removeprefix("practice-").split("-", 1)[0]
        code = row.get("returncode")
        expected = (-signal.SIGXCPU, -signal.SIGKILL)
        if code not in expected or row.get("detail"):
            raise RuntimeError(f"Inspect inconclusive worker error before Eye release: {name}: {row}")
        if CASES[label] == "A":
            packet_path, truth_path, _ = frozen_run.paths(label)
            packet, truth = read(packet_path), read(truth_path)
            for premise, limit in PREMISES.items():
                assert verify(packet, packet["windows"], truth, *BOUNDS[variant], limit)
            known_replay[name] = "Full physical replay under both premises implies every nested rung."
        reason = "process CPU limit signal" if code == -signal.SIGXCPU else "worker received SIGKILL"
        summary["jobs"][name] = row | dict(label=label, variant=variant,
            truth_audits=known_replay.get(name, {}),
            premises={p: dict(status="NO_VERDICT", detail=reason, deepest_rung=None)
                      for p in PREMISES})
    for label, law in CASES.items():
        if law != "shuffle":
            continue
        donor = label.removeprefix("shuffle-")
        for variant in BOUNDS:
            parent = summary["jobs"][f"practice-{variant}-{donor}"]
            row = summary["jobs"][f"practice-{variant}-{label}"]
            if not row["premises"]:
                row["premises"] = {p: a | dict(cpu_seconds=0.0, inherited_from=donor)
                                   for p, a in parent["premises"].items()}
    assert all(not summary["gates"][v]["passed"] for v in BOUNDS)
    summary["accounting_recovery"] = dict(raw=pin(OUT / "STAGE2_RAW.json"),
        interrupted=sorted(failed), physical_membership_replayed=known_replay,
        rule="No verdict, no CPU estimate and no gate credit for interrupted workers. "
             "Synthetic physical replay rechecks any affected planted model.")
    write(path, summary)
    receipt("PRACTICE_ACCOUNTING", status="COMPLETE", interruptions=sorted(failed),
            adjusted_receipt=pin(path))


def eye_child(name, variant, premise, gate_text):
    check_clock(30)
    check_disk()
    gate = gate_text == "True"
    packet = read(frozen_run.GENERATED_EYE)
    bounds, limit = BOUNDS[variant], PREMISES[premise]
    budget = EYE_CAP if gate else EYE_WEAK_CAP
    progress = frozen_run.JOBS / f"{name}-progress.json"
    result_path = frozen_run.JOBS / f"{name}.json"
    elapsed = process_time()
    original_solve = Encoding.solve

    def marked_solve(self, deadline, assumptions=()):
        write(progress, {"deepest_rung": len(self.charts), "cpu_seconds": process_time() - elapsed})
        return original_solve(self, deadline, assumptions)

    with patch.object(Encoding, "solve", marked_solve):
        signal.setitimer(signal.ITIMER_PROF, budget - 0.15)
        result, witness = branch(packet, bounds, limit, budget - 0.4)
        signal.setitimer(signal.ITIMER_PROF, 0)
    result.update(variant=variant, premise=premise, gate=gate, budget=budget)
    write(result_path, result)
    if result["status"] == "UNSAT":
        before = process_time()
        signal.setitimer(signal.ITIMER_PROF, 599.8)
        result["confirmation"] = second_check(packet, bounds, limit, result, 599.0)
        signal.setitimer(signal.ITIMER_PROF, 0)
        result["confirmation_cpu_seconds"] = process_time() - before
    elif witness and gate:
        signal.setitimer(signal.ITIMER_PROF, PROBE_CAP - 0.15)
        result["implications"] = probes(packet, bounds, limit, PROBE_CAP - 0.4, witness)
        signal.setitimer(signal.ITIMER_PROF, 0)
    write(result_path, result)


def guarded_jobs(kind, items):
    if kind != "eye":
        return ORIGINAL_JOBS(kind, items)
    results = {}
    for i in range(0, len(items), 2):
        members = items[i:i + 2]
        active = {}
        try:
            for name, args in members:
                check_clock(30)
                check_disk()
                path = frozen_run.JOBS / f"{name}.json"
                assert not path.exists(), f"One-run rule: existing result for {name}"
                with path.with_suffix(".log").open("w") as log:
                    process = subprocess.Popen([sys.executable, "-B", __file__, "child", name, *args],
                                               cwd=ROOT, stdout=log, stderr=log)
                active[name] = process, path, args
            while active:
                check_clock(20)
                for name, (process, path, args) in list(active.items()):
                    pid, wait_status, usage = os.wait4(process.pid, os.WNOHANG)
                    if not pid:
                        continue
                    code = process.returncode = os.waitstatus_to_exitcode(wait_status)
                    child_cpu = usage.ru_utime + usage.ru_stime
                    if code == 0:
                        result = read(path)
                    elif code == -signal.SIGPROF:
                        if path.exists():
                            result = read(path)
                            result["follow_up"] = "CAPPED at the frozen follow-up CPU limit"
                        else:
                            variant, premise, gate = args
                            budget = EYE_CAP if gate == "True" else EYE_WEAK_CAP
                            progress = frozen_run.JOBS / f"{name}-progress.json"
                            last = read(progress) if progress.exists() else {}
                            result = dict(status="CAPPED", budget=budget, variant=variant, premise=premise,
                                gate=gate == "True", cpu_seconds=budget,
                                deepest_rung=last.get("deepest_rung"),
                                method="OS process-timer cap", last_progress=last,
                                cpu_accounting="Nominal search cap. Child rusage includes startup.")
                    else:
                        raise RuntimeError(f"{name} exited {code}: {path.with_suffix('.log').read_text()[-1500:]}")
                    result["child_cpu_seconds"] = child_cpu
                    results[name] = result
                    print(f"{kind} {name} {result['status']}", flush=True)
                    del active[name]
                if active:
                    sleep(2)
        finally:
            for process, _, _ in active.values():
                if process.poll() is None:
                    process.terminate()
            for process, _, _ in active.values():
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    return results


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "child":
        eye_child(*sys.argv[2:])
        return
    assert not frozen_run.GENERATED_EYE.exists()
    check_clock(30)
    practice_accounting()
    receipt("RELEASE_GUARD", status="READY", free_bytes=check_disk(), guard=pin(Path(__file__)),
            reason="A late solver chunk overran the synthetic case boundary and a practice worker "
                   "ended without a verdict. An independent OS process CPU timer enforces the "
                   "frozen Eye cap without changing equations, ladder, input, seed or solver.")
    with patch.object(frozen_run, "run_jobs", guarded_jobs):
        frozen_run.eye()


if __name__ == "__main__":
    main()
