"""Run longer, resumable searches on the opened Scale31 practice panel."""
import argparse
import fcntl
import os
from pathlib import Path
import shutil
from statistics import median
import tempfile
import time

from lj1532_runtime import BULK, OUT, WORK, awake, handle_signals, setup, utc, write
from sc1409_replay_io import pin, read, verify
from sc1527_runtime import Child

PLAN = OUT / "PLAN.json"
VALID_SOLVER_STATES = {"CAPPED", "TEXT_LIMIT", "EXHAUSTED", "UNSAT", "UNSAT_ROOT"}


def load_frozen_plan():
    from sc1527_measure import verify_plan
    from sc1527_prepare import PLAN as SCALE_PLAN

    plan = read(PLAN)
    assert Path(verify(plan["scale31_freeze"])["path"]) == SCALE_PLAN
    verify(plan["scale31_timings"])
    verify(plan["scale31_c1_archive"])
    stack = read(verify(plan["scale31_solver_stack"])["path"])
    for source in stack["solver_stack"]:
        verify(source)
    scale = verify_plan()
    assert plan["disk_floor_bytes"] == scale["disk_floor_bytes"]
    assert plan["watchdog_bytes_per_solver"] == scale["watchdog_bytes"]
    assert plan["text_limit"] == scale["text_limit"]
    return plan, scale


class Attempt:
    def __init__(self, work, cell, plan, scale):
        from cl1466_engine import load_case
        from sc1527_measure import result_path, run_job

        self.cell = cell
        self.plan = plan
        self.scale = scale
        self.entry = scale["cases"][cell["case"]]
        self.case = load_case(self.entry["clause"]["path"])
        folder = tempfile.mkdtemp(prefix=cell["id"] + "-", dir=work / "attempts")
        self.folder = Path(os.path.relpath(folder))
        (self.folder / "outputs").mkdir()
        self.path = result_path(self.folder, cell["id"])
        self.first = None
        self.last_snapshot = None
        self.count = 0
        self.cap = cell["cap_seconds"]
        job = run_job(cell["id"], self.entry, self.cap, scale["text_limit"], self.folder)
        self.child = Child(job, self.folder, float("inf"))

    @property
    def cutoff(self):
        if self.first is None:
            return self.cap
        return min(self.cap, self.first + self.plan["collection_seconds_after_first_replayed_certificate"])

    def snapshot(self):
        if not self.path.exists():
            return {}
        raw = read(self.path)
        self.count = len(raw["certificates"])
        return raw

    def observe_first(self):
        from ds1484_packets import replay
        from sc1409_replay_io import text_hash
        from sc1527_measure import candidates

        if self.first is not None or not self.path.exists():
            return
        stat = self.path.stat()
        fingerprint = (stat.st_ino, stat.st_mtime_ns)
        if fingerprint == self.last_snapshot:
            return
        self.last_snapshot = fingerprint
        raw = self.snapshot()
        records = candidates(raw, self.cap, self.scale["watchdog_bytes"])
        if records:
            first = records[0]
            assert len(replay(self.case.packet(), first["witness"])) == 1027
            assert first["text_sha256"] == text_hash(first["witness"]["plaintext"])
            self.first = raw["solver_startup_seconds"] + first["seconds"]

    def progress(self):
        return dict(cell=self.cell, attempt=str(self.folder), pid=self.child.proc.pid,
                    launched_utc=self.child.launched, free_bytes_before=self.child.free,
                    awake_seconds=awake() - self.child.began, peak_rss_bytes=self.child.peak,
                    first_certificate_seconds=self.first, snapshot_certificates=self.count,
                    current_cutoff_seconds=self.cutoff)

    def poll(self):
        stop = None
        if self.cutoff < self.cap and awake() - self.child.began >= self.cutoff:
            stop = "collection"
        timing = self.child.poll(stop)
        if timing is None:
            self.observe_first()
        return timing

    def grade(self, timing, plan_pin):
        from sc1527_measure import assess, candidates

        sealed_output = pin(self.path) if self.path.is_file() else None
        raw = self.snapshot()
        # A final snapshot can contain the first certificate even when the parent
        # has already reaped the child.
        self.observe_first()
        certificates = candidates(raw, self.cutoff, self.scale["watchdog_bytes"])
        assert not raw or raw["arm"] == self.scale["arm"]
        info = assess(self.entry, certificates, self.scale, include_text=False)
        assert sealed_output is None or pin(self.path) == sealed_output
        first = certificates[0]["seconds"] + raw["solver_startup_seconds"] if certificates else None
        stop = timing["watchdog"]
        status = raw.get("status", "BEFORE_SNAPSHOT")
        evaluable = (status in VALID_SOLVER_STATES and raw.get("replay_rejections") == 0
                     and (stop in {"time", "collection"} or (stop is None and timing["returncode"] == 0)))
        planted = self.entry["answer"] is not None
        pick = info["C1"]
        passed = bool(evaluable and planted and pick and pick["correct"] >= self.scale["minimum_characters"]
                      and pick["equivalent"] and pick["exact_messages"] == 9)
        return dict(info, cell=self.cell, plan=plan_pin, status=status, evaluable=evaluable,
                    first_certificate_seconds=first, collection_cutoff_seconds=self.cutoff,
                    first_model_seconds=raw.get("first_model_seconds"), qualified=passed,
                    wrong_pick=bool(planted and pick and not passed),
                    exact_messages_per_certificate=9 if certificates else None,
                    complete_sat_models=raw.get("complete_sat_models"), sat=raw.get("sat"),
                    timing=timing, sealed_output=sealed_output)


def summary(records, plan):
    scale = read(plan["scale31_timings"]["path"])["measured_seconds"]
    archive = read(plan["scale31_c1_archive"]["path"])["runs"]
    fi1 = archive["31_fi1"]
    assert fi1["evaluable"] and fi1["C1"]["correct"] == 1024
    assert fi1["C1"]["exact_messages"] == 9 and fi1["C1"]["equivalent"]
    passes_31 = ["31_fi1"]
    wrong_picks = []
    historical_only = set(archive) - set(records)
    for name in sorted(historical_only - {"31_null"}):
        row = archive[name]
        pick = row["C1"]
        if pick and not (row["evaluable"] and pick["correct"] >= 1007 and pick["equivalent"]
                         and pick["exact_messages"] == 9):
            wrong_picks.append(name)

    for name, row in records.items():
        if row["wrong_pick"]:
            wrong_picks.append(name)
        if name == "31_null":
            continue
        if name.startswith("31_") and row["qualified"]:
            passes_31.append(name)
        n, label = name.split("_")
        first = row["first_certificate_seconds"]
        if row["evaluable"] and first is not None:
            scale[label][n] = [first, first]
        elif row["evaluable"] and row["status"] == "CAPPED":
            scale[label][n][0] = max(scale[label][n][0], row["cell"]["cap_seconds"])

    pairs = {"29_to_30": [], "30_to_31": []}
    for label, sizes in scale.items():
        for lower, upper in (("29", "30"), ("30", "31")):
            left, right = sizes[lower], sizes[upper]
            if left[1] is not None and right[1] is not None:
                pairs[f"{lower}_to_{upper}"].append(
                    dict(text=label, smaller_seconds=left[1], larger_seconds=right[1],
                         ratio=right[1] / left[1]))

    def ratio_stats(rows):
        ratios = [row["ratio"] for row in rows]
        return dict(count=len(ratios), median=median(ratios) if ratios else None,
                    range=[min(ratios), max(ratios)] if ratios else None)

    null = records["31_null"]
    silent = null["evaluable"] and null["C1"] is None
    dev_pass = len(passes_31) >= 3 and not wrong_picks and silent
    new_certificates_31 = {name: row["first_certificate_seconds"] for name, row in records.items()
                           if name.startswith("31_") and name != "31_null" and row["evaluable"]
                           and row["first_certificate_seconds"] is not None}
    return dict(archived_fi1=fi1["C1"], passes_31=passes_31, wrong_picks=wrong_picks,
                new_certificates_31=new_certificates_31, matched_shuffle_silent=silent, dev_pass=dev_pass,
                disposition="REOPEN_SEALED_FRESH_31_CARD_GATE" if dev_pass else "DECK_LINE_AT_REST",
                owner_gate_credit=0, measured_seconds_intervals=scale, uncapped_pairs=pairs,
                growth_by_transition={key: ratio_stats(rows) for key, rows in pairs.items()},
                pooled_growth=ratio_stats(pairs["29_to_30"] + pairs["30_to_31"]))


def run(work, cells, plan, scale, workers, resume, smoke, check_stop):
    started = awake()
    started_free = shutil.disk_usage(work).free
    plan_pin = pin(PLAN)
    records = {}
    active = {}
    pending = []
    progress_path = work / "PROGRESS.json"
    result_path = work / "RESULT.json"
    if not resume and (progress_path.exists() or result_path.exists()):
        raise RuntimeError("Existing state requires --resume")
    for cell in cells:
        path = work / "cells" / f"{cell['id']}.json"
        if path.exists():
            record = read(path)
            assert record["cell"] == cell and record["plan"] == plan_pin
            assert record["timing"]["reaped"]
            if record["sealed_output"]:
                verify(record["sealed_output"])
            records[cell["id"]] = record
        else:
            pending.append(cell)
    skipped = list(records)
    last = 0.0

    def progress(status, *, persist=True, **extra):
        nonlocal last
        last = awake()
        state = dict(status=status, utc=utc(), awake_seconds_this_run=last-started, plan=plan_pin,
                     workers=workers, free_bytes_at_start=started_free, free_bytes=shutil.disk_usage(work).free,
                     finished=list(records), skipped_on_resume=skipped, done=records,
                     active={name: child.progress() for name, child in active.items()},
                     pending=[cell["id"] for cell in cells if cell["id"] not in records and cell["id"] not in active],
                     **extra)
        if persist:
            write(progress_path, state)
        return state

    progress("RUNNING")
    try:
        for name in skipped:
            print(f"Skipping finished cell {name}", flush=True)
        while active or pending:
            check_stop()
            while len(active) < workers and pending:
                cell = pending.pop(0)
                name = cell["id"]
                active[name] = Attempt(work, cell, plan, scale)
                print(f"Started {name} (PID {active[name].child.proc.pid})", flush=True)
                progress("RUNNING")
                check_stop()
            for name, attempt in list(active.items()):
                first_before_poll = attempt.first
                timing = attempt.poll()
                if timing is not None:
                    record = attempt.grade(timing, plan_pin)
                    write(work / "cells" / f"{name}.json", record)
                    records[name] = record
                    del active[name]
                    print(f"Finished {name}: {record['status']} and {record['certificates']} certificates", flush=True)
                    progress("RUNNING")
                elif attempt.first != first_before_poll:
                    progress("RUNNING")
            if active and awake() - last >= plan["checkpoint_seconds"]:
                for attempt in active.values():
                    attempt.snapshot()
                progress("RUNNING")
            if active:
                time.sleep(.5)
        check_stop()
        grade = {} if smoke else {"grade": summary(records, plan)}
        final = progress("COMPLETE", persist=False, **grade)
        write(result_path, final)
        write(progress_path, final)
    except BaseException as error:
        interrupted = {}
        for name, attempt in active.items():
            interrupted[name] = attempt.child.poll("interrupted")
        active.clear()
        progress("INTERRUPTED" if isinstance(error, KeyboardInterrupt) else "ERROR",
                 reason=repr(error), interrupted_attempts=interrupted)
        if isinstance(error, KeyboardInterrupt):
            return 130
        raise

    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--smoke", action="store_true", help="Use only the local FI1 resume rehearsal")
    args = parser.parse_args()
    work = WORK / "smoke" if args.smoke else BULK
    setup(work)
    plan, scale = load_frozen_plan()
    if args.smoke:
        workers = 1
        plan["checkpoint_seconds"] = 15
        cells = [dict(id="stand_in", case="29_fi1", cap_seconds=180),
                 dict(id="interruptible", case="29_fi1", cap_seconds=40)]
    else:
        workers = int(os.environ.get("LONGJOB_WORKERS", "2"))
        if not 1 <= workers <= plan["workers"]:
            parser.error("LONGJOB_WORKERS must be 1 or 2")
        cells = [dict(cell, id=cell["case"]) for cell in plan["cells_in_launch_order"]]
    # A launcher restart must retain the finished-cell registry and its attempt paths.
    for path in (work / "cells", work / "attempts"):
        path.mkdir(exist_ok=True)
    with (work / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        check_stop = handle_signals()
        return run(work, cells, plan, scale, workers, args.resume, args.smoke, check_stop)


if __name__ == "__main__":
    raise SystemExit(main())
