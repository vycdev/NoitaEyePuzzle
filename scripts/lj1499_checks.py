"""One-worker watchdog and preserved-checkpoint checks for the 31-card puzzle job."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time
from unittest.mock import patch

import es1487_long as runner
import es1487_watch as frozen_watch
import lj1499_watch as watch
from sc1409_replay_io import pin, read, write

BULK = Path("generated/lj1499")
RECEIPTS = Path("results/ljfix31_1499_20261120")


def stamp():
    elapsed = (time.monotonic_ns() - int((BULK / "start_monotonic_ns").read_text())) / 1e9
    assert 0 <= elapsed < 7200, elapsed
    return dict(utc=frozen_watch.utc(), elapsed_awake_seconds=elapsed)


def assert_gone(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return
    raise AssertionError(f"Owned child {pid} was not reaped")


def watchdog_checks():
    start = stamp()
    work = BULK / "watchdog"
    (work / "outputs").mkdir(parents=True, exist_ok=True)
    outcomes = {}
    for kind in ("time", "memory", "stop"):
        cap = .3 if kind == "time" else 8
        job = frozen_watch.Job(kind, cap, lambda _: [
            frozen_watch.PYTHON, "-B", "-c", "import time; time.sleep(30)",
        ])
        child = watch.Child(job, work, lambda: 3600)
        pid = child.proc.pid
        try:
            if kind == "stop":
                os.kill(pid, 0)
                child.stop()
                child.stop()
                outcomes[kind] = dict(returncode=child.proc.returncode)
            else:
                timing_path = work / "outputs" / f"{kind}.timing.json"
                if kind == "memory":
                    with patch.object(watch, "resident", return_value=4 * watch.GIB):
                        result = child.poll()
                else:
                    result = None
                    while result is None and watch.awake() - child.began < 5:
                        time.sleep(.05)
                        result = child.poll()
                assert result and read(timing_path) == result
                assert result["watchdog"] == kind and result["reaped"]
                assert (result["awake_seconds"] >= cap) == (kind == "time")
                outcomes[kind] = dict(awake_seconds=result["awake_seconds"], watchdog=result["watchdog"],
                                      timing=pin(timing_path), returncode=result["returncode"])
            assert child.proc.returncode == -signal.SIGKILL
            assert_gone(pid)
            outcomes[kind].update(pid=pid, pid_probe="ProcessLookupError")
        finally:
            child.stop()
    return dict(start=start, end=stamp(), cases=outcomes, permission_errors=0)


def deadline_checks():
    state = BULK / "toy-current.json"
    accepted = 100_000
    deadline = accepted + 44 * 3600
    write(state, dict(name="toy", clone=str(Path.cwd()), accepted=accepted, deadline=deadline))
    with patch.object(runner, "awake", return_value=4000) as awake, \
            patch.object(runner.time, "time", return_value=accepted + 2 * 3600) as wall:
        first = runner.remaining_clock("toy", state)
        assert first() == 42 * 3600
        awake.return_value += 120
        wall.return_value += 120
        assert first() == 42 * 3600 - 120
        restarted = runner.remaining_clock("toy", state)
        assert restarted() == first()
        wall.return_value -= 60
        assert restarted() == 42 * 3600 - 120
        wall.return_value = deadline
        assert restarted() == 0
        local = runner.remaining_clock(None, state)
        assert local() == 44 * 3600
    return dict(acceptance_hours=44, first_start_hours_remaining=42,
                awake_seconds_before_restart=120, remaining_seconds_at_restart=151080,
                still_uses_absolute_deadline=True, local_awake_guard_after_wall_rollback=True,
                standalone_hours=44)


def manifest_hash(path):
    manifest = {}
    for item in sorted(path.rglob("*")):
        if item.is_file():
            data = pin(item)
            manifest[item.relative_to(path).as_posix()] = [data["bytes"], data["sha256"]]
    expected = read(BULK / "checkpoint-manifest.json")
    assert manifest == expected, set(manifest) ^ set(expected)
    return pin(path / "PROGRESS.json")["sha256"]


def child_pids(pid):
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    function = libproc.proc_listchildpids
    function.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_int)
    function.restype = ctypes.c_int
    buf = (ctypes.c_int * 16)()
    count = function(pid, buf, ctypes.sizeof(buf))
    assert 0 <= count < len(buf), (pid, count, ctypes.get_errno())
    return tuple(buf[:count])


def run_and_interrupt(scratch, log, delay, command):
    progress = scratch / runner.WORK / "PROGRESS.json"
    started = watch.awake()
    before = read(progress)["checkpoint_utc"]
    environment = dict(os.environ, LONGJOB_WORKERS="1")
    environment.pop("LONGJOB_NAME", None)
    with log.open("w") as stream:
        process = subprocess.Popen(command, cwd=scratch, stdout=stream, stderr=subprocess.STDOUT, env=environment)
        try:
            while watch.awake() - started < delay + 30:
                assert process.poll() is None, log.read_text()
                state = read(progress)
                if watch.awake() - started >= delay and state["checkpoint_utc"] != before and state["active"]:
                    pids = child_pids(process.pid)
                    if pids:
                        pid, = pids
                        assert not child_pids(pid)
                        os.kill(pid, 0)
                        before_signal = pin(progress)
                        process.terminate()
                        assert process.wait(timeout=30) == 75, log.read_text()
                        assert_gone(pid)
                        return state, dict(pid=pid, pid_probe="ProcessLookupError",
                                           runner_pid=process.pid, runner_exit=process.returncode,
                                           elapsed_awake_seconds=watch.awake() - started,
                                           before_signal_progress=before_signal["sha256"])
                time.sleep(1)
            raise RuntimeError(f"Timed out waiting for a live shard. See {log}.")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=30)


def preserved_resume():
    start = stamp()
    scratch = BULK / "resume-scratch"
    scratch.mkdir()
    initial = read(runner.WORK / "PROGRESS.json")
    completed = {ident: row for ident, row in initial["units"].items() if row["done"]}
    finished_files = [item for item in (runner.WORK / "outputs").iterdir()
                      if any(item.name.startswith(f'{attempt["job"]}.') for row in completed.values()
                             for attempt in row["attempts"])]
    old_hash = manifest_hash(runner.WORK)
    try:
        shutil.copytree(runner.WORK, scratch / runner.WORK)
        (scratch / "scripts").symlink_to(Path("scripts").resolve(), target_is_directory=True)
        plan = read(runner.PLAN)
        support = {runner.PLAN, runner.THRESHOLDS}
        for entry in plan["cases"].values():
            case = runner.load_case(entry["clause"]["path"])
            support.update(map(Path, (case.lm, case.source_model)))
            if entry["answer"]:
                support.add(Path(entry["answer"]["path"]))
        for path in support:
            assert path.is_file(), path
            if (scratch / path).exists():
                continue
            (scratch / path).parent.mkdir(parents=True, exist_ok=True)
            (scratch / path).symlink_to(path.resolve())
        command = [str(runner.PYTHON), "-B", str(runner.HERE), "--resume"]
        first_live, first_process = run_and_interrupt(scratch, BULK / "resume-first.log", 125, command)
        progress = scratch / runner.WORK / "PROGRESS.json"
        first = read(progress)
        first_sha = pin(progress)["sha256"]
        second_live, second_process = run_and_interrupt(scratch, BULK / "resume-second.log", 30, command)
        second = read(progress)
        second_sha = pin(progress)["sha256"]
        assert old_hash != first_sha != second_sha and old_hash != second_sha
        assert all(state["protocol_sha256"] == initial["protocol_sha256"]
                   for state in (first_live, first, second_live, second))
        assert all(state["units"][ident] == row for state in (first_live, first, second_live, second)
                   for ident, row in completed.items())
        assert all(pin(path)["sha256"] == pin(scratch / path)["sha256"] for path in finished_files)
        recovered = {}
        for ident, row in initial["active"].items():
            attempt, = first["units"][ident]["attempts"]
            assert attempt["job"] == row["job"] and attempt["status"] == "interrupted_before_timing"
            assert attempt["charged"] == row["seconds"] == first["units"][ident]["charged"]
            assert first["units"][ident]["done"] and second["units"][ident] == first["units"][ident]
            recovered[ident] = attempt
        pending, = first_live["active"]
        interrupted = first["units"][pending]["attempts"][-1]
        assert interrupted["status"] == "interrupted_reaped"
        branch = next(task for task in plan["tasks"] if task["id"] == pending)
        assert not first["units"][pending]["done"] and not first["active"]
        retried = second["units"][pending]["attempts"][-1]
        assert retried["job"] != interrupted["job"]
        assert retried["seconds"] == branch["seconds"] - first["units"][pending]["charged"]
        assert any(row["job"] == retried["job"] for row in second_live["active"].values()) or second["units"][pending]["done"]
        assert not second["active"]
        original_outputs = {p.name for p in (runner.WORK / "outputs").glob("long_*.json")}
        snapshots = {p.stem: read(p) for p in (scratch / runner.WORK / "outputs").glob("long_*.json")
                     if p.name not in original_outputs
                     and p.name.count(".") == 1}
        assert snapshots
        certificates = readable = 0
        for job, snapshot in snapshots.items():
            rows = snapshot["certificates"]
            certificates += len(rows)
            if rows:
                label = job.split("_")[1]
                case = runner.load_case(plan["cases"][label]["clause"]["path"])
                model = runner.Model(case)
                readable += sum(model.score(row["witness"]["plaintext"], 4) >= -2.46 for row in rows)
        report = dict(start=start, retained_finished=sorted(completed), finished_files_unchanged=len(finished_files),
                      protocol_sha256=initial["protocol_sha256"], recovered_crash_attempts=recovered,
                      first_interrupt=dict(first_process, branch=pending, attempt=interrupted),
                      restart=dict(second_process, branch=pending, attempt=retried),
                      progress_checkpoints=dict(initial=old_hash, after_first_interrupt=first_sha,
                                                after_second_interrupt=second_sha),
                      new_solver_snapshots=len(snapshots),
                      new_certificates=certificates, readable_certificates=readable)
    finally:
        shutil.rmtree(scratch)
    assert manifest_hash(runner.WORK) == old_hash
    return dict(report, end=stamp(), scratch_removed=not scratch.exists(), preserved_manifest_unchanged=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("watchdog", "resume"))
    args = parser.parse_args()
    try:
        result = (dict(watchdog_checks(), deadline=deadline_checks()) if args.stage == "watchdog"
                  else preserved_resume())
    except Exception as error:
        write(RECEIPTS / f"{args.stage}.json", dict(status="FAIL", error=repr(error), **stamp()))
        raise
    write(RECEIPTS / f"{args.stage}.json", dict(status="PASS", **result))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
