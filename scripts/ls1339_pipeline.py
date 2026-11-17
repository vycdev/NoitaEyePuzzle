"""Finish the frozen study after training; at most two numerical workers.

The coordinator sleeps between status updates. It never reads evaluator
answers until all development outputs are sealed, and never reads Eye input.
"""
from ls1339_precheck import *
import signal

TAGS = ["en_25_NONE_1309001", "en_25_NONE_1309002", "fi_25_NONE_1309001", "fi_25_NONE_1309002"]
active = []


def read(path):
    return json.loads(Path(path).read_text())


def remaining():
    return 14400 - (dt.datetime.now(dt.timezone.utc) - START).total_seconds()


def status(phase):
    curve = read(R / "LEARNING_CURVE.json")["curve"]
    point = curve[-1]
    value = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), phase=phase,
        training_seconds=round(point["seconds"], 1), training_sets=point["samples"],
        validation={row["language"]: round(100 * row["network_accuracy"], 3) for row in point["rows"]},
        controls_sealed=sum((R / ("SEAL_" + tag + "_C.json")).exists() for tag in TAGS),
        warm_arms_sealed=sum((R / ("SEAL_" + tag + "_W.json")).exists() for tag in TAGS),
        remaining_task_seconds=round(remaining(), 1))
    write(R / "STUDY_PROGRESS.json", value)
    print(json.dumps(value), flush=True)


def run(args, label, timeout):
    clock("pipeline_" + label + "_before")
    stream = (G / "tmp" / ("pipeline_" + label + ".log")).open("w")
    child = subprocess.Popen([PY, "-B", *args], stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    active.append(child)
    try:
        rc = child.wait(timeout=min(timeout, remaining() - 90))
        assert rc == 0, (label, rc, (G / "tmp" / ("pipeline_" + label + ".log")).read_text()[-2000:])
    finally:
        if child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        active.remove(child)
        stream.close()


def batch(tags):
    assert len(tags) <= 2
    assert remaining() >= 1260 + 120
    children = []
    try:
        for tag in tags:
            if (R / ("SEAL_" + tag + "_W.json")).exists():
                continue
            stream = (G / "tmp" / ("pipeline_" + tag + "_W.log")).open("w")
            child = subprocess.Popen([PY, "-B", "scripts/ls1339_solver.py", "solve", tag, "W"],
                stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
            children.append((tag, child, stream, time.monotonic()))
            active.append(child)
        while any(child.poll() is None for _, child, _, _ in children):
            status("W:" + ",".join(tags))
            assert remaining() > 90
            assert all(time.monotonic() - started < 1260 for _, _, _, started in children), "SOLVER_CONTROLLER_CAP"
            time.sleep(min(50, max(1, remaining() - 90)))
        for tag, child, _, _ in children:
            assert child.wait() == 0, (tag, child.returncode)
            assert (R / ("SEAL_" + tag + "_W.json")).exists()
    finally:
        for tag, child, stream, _ in children:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
            active.remove(child)
            stream.close()


def main():
    priority()
    def interrupted(*_):
        raise KeyboardInterrupt("OWN_PIPELINE_TERMINATED")
    signal.signal(signal.SIGTERM, interrupted)
    while not (R / "TRAINING_DONE.json").exists() or not all((R / ("SEAL_" + tag + "_C.json")).exists() for tag in TAGS):
        status("training_and_C")
        assert remaining() > 3840, "INSUFFICIENT_TIME_FOR_FROZEN_STAGE2_AND_NULL"
        time.sleep(50)
    run(["scripts/ls1339_finish.py", "freeze"], "freeze", 30)
    status("stage1_sealed")
    for offset in (0, 2):
        batch(TAGS[offset:offset + 2])
    run(["scripts/ls1339_solver.py", "grade"], "development_grade", 30)
    dev = read(R / "DEVELOPMENT.json")
    if dev["GO"]:
        run(["scripts/ls1339_fresh.py", "freeze"], "fresh_protocol", 30)
        # A full fresh cohort needs three20-minute batches. Do not create
        # partial cohorts that cannot finish under this task's hard cap.
        write(R / "FRESH_STAGE.json", dict(status="SKIPPED_TIME", GO=True,
            required_seconds=3600, remaining_seconds=remaining(),
            protocol=pin(R / "FRESH_PROTOCOL.json"), reason="four-hour cap leaves less than a full five-call fresh cohort plus closeout"))
        assert remaining() < 3600 + 300, "FRESH_TIME_AVAILABLE_REQUIRES_RUN"
    else:
        write(R / "FRESH_STAGE.json", dict(status="SKIPPED_RULE", GO=False,
            reason="W certified no development packet and median gain was below150"))
    batch(["null25"])
    run(["scripts/ls1339_solver.py", "grade-null"], "null_grade", 30)
    run(["scripts/ls1339_replay.py"], "replay", 180)
    run(["scripts/ls1339_finish.py", "manifest"], "manifest", 120)
    status("study_complete")
    write(R / "PIPELINE_DONE.json", dict(status="COMPLETE", checkpoint=clock("pipeline_complete"),
        development=pin(R / "DEVELOPMENT.json"), null=pin(R / "NULL.json"), replay=pin(R / "REPLAY.json"),
        pending="final note, pending rows, artifact-budget check, commit/push and conditional longjob request"))


if __name__ == "__main__":
    main()
