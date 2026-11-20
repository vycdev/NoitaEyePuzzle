"""Run and interrupt the task-local FI1 rehearsal, then verify CLI resume."""
import subprocess
import time

from lj1532_runtime import OUT, PYTHON, START, WORK, awake, checkpoint, handle_signals, setup
from sc1409_replay_io import pin, read, text_hash, verify


def wait_for(path, condition, deadline, child, check_stop):
    while awake() < deadline:
        check_stop()
        if path.is_file():
            state = read(path)
            if condition(state):
                return state
        if child.poll() is not None:
            raise RuntimeError(f"Wrapper exited early with status {child.returncode}")
        time.sleep(.5)
    raise TimeoutError(f"Checkpoint not reached before deadline: {path}")


def check_grading():
    from cl1466_engine import load_case
    from ds1484_packets import replay
    from lj1532_job import load_frozen_plan, summary

    plan, scale = load_frozen_plan()
    archived = read(plan["scale31_c1_archive"]["path"])["runs"]["31_fi1"]
    output = verify(archived["output"])
    digest = archived["C1"]["sha256"]
    hit, = [row for row in read(output["path"])["certificates"] if row["text_sha256"] == digest]
    entry = scale["cases"]["31_fi1"]
    packet = load_case(entry["clause"]["path"]).packet()
    found = replay(packet, hit["witness"])
    truth = replay(packet, read(entry["answer"]["path"]))
    assert text_hash(hit["witness"]["plaintext"]) == digest
    correct = sum(a == b for a, b in zip(found, truth, strict=True))
    assert len(found) == 1027 and correct == archived["C1"]["correct"] == 1024

    silent = dict(evaluable=True, C1=None, wrong_pick=False)
    base = summary({"31_null": silent}, plan)
    assert base["pooled_growth"]["count"] == 3
    assert abs(base["pooled_growth"]["median"] - 3.6018692219367394) < 1e-12
    assert not base["dev_pass"]

    # These stand-in timings exercise grading only and add no observations.
    fake_pass = dict(evaluable=True, wrong_pick=False, qualified=True, first_certificate_seconds=3600)
    two_passes = {"31_en1": fake_pass, "31_fi0": fake_pass, "31_null": silent}
    passed = summary(two_passes, plan)
    assert passed["dev_pass"] and passed["pooled_growth"]["count"] == 4
    assert not summary(dict(two_passes, **{"31_null": dict(silent, C1={"correct": None})}), plan)["dev_pass"]
    assert not summary(dict(two_passes, **{"31_null": dict(silent, evaluable=False)}), plan)["dev_pass"]
    wrong = dict(fake_pass, wrong_pick=True, qualified=False)
    assert not summary(dict(two_passes, **{"31_en0": wrong}), plan)["dev_pass"]
    return dict(observed_archive_pairs=3, fixture_dev_pass=True, fixture_controls_reject=True,
                archived_fi1_pick=dict(text_sha256=digest, exact_messages=9, correct=correct, output=output))


def main():
    setup()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    check_stop = handle_signals()
    stage = checkpoint("STAGE1_START", status="RUNNING", plan=pin(OUT / "PLAN.json"))
    deadline = read(START)["awake_origin"] + min(stage["awake_seconds"] + 4500, 9000 - 1200)
    assert deadline - awake() > 270
    smoke = WORK / "smoke"
    progress = smoke / "PROGRESS.json"
    finished_path = smoke / "cells/stand_in.json"
    command = [PYTHON, "-B", "scripts/lj1532_job.py", "--smoke"]
    child = None
    try:
        grading = check_grading()
        with (WORK / "smoke_first.log").open("w") as log:
            child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        heartbeat = wait_for(progress, lambda p: p["active"].get("stand_in", {}).get("awake_seconds", 0)
                             >= 14, deadline, child, check_stop)
        running = wait_for(progress, lambda p: p["finished"] == ["stand_in"] and
                           "interruptible" in p["active"], deadline, child, check_stop)
        finished = read(finished_path)
        before = pin(finished_path)
        assert finished["evaluable"] and finished["certificates"] > 0
        assert finished["timing"]["awake_seconds"] >= 178 and finished["timing"]["reaped"]
        original_attempt = running["active"]["interruptible"]["attempt"]
        child.terminate()
        assert child.wait(timeout=15) == 130
        interrupted = read(progress)
        timed = interrupted["interrupted_attempts"]["interruptible"]
        assert interrupted["status"] == "INTERRUPTED" and timed["reaped"]
        assert timed["watchdog"] == "interrupted" and timed["returncode"] < 0
        assert not (smoke / "cells/interruptible.json").exists()

        with (WORK / "smoke_resume.log").open("w") as log:
            child = subprocess.Popen(command + ["--resume"], stdout=log, stderr=subprocess.STDOUT)
        resumed = wait_for(progress, lambda p: p["status"] == "RUNNING" and
                           "interruptible" in p["active"], deadline, child, check_stop)
        assert resumed["skipped_on_resume"] == ["stand_in"]
        resumed_attempt = resumed["active"]["interruptible"]["attempt"]
        assert resumed_attempt != original_attempt
        assert child.wait(timeout=min(55, deadline - awake())) == 0
        result = read(smoke / "RESULT.json")
        assert result["status"] == "COMPLETE" and result["finished"] == ["stand_in", "interruptible"]
        assert result["done"]["interruptible"]["timing"]["reaped"]
        assert pin(finished_path) == before
        assert len(list((smoke / "attempts").glob("stand_in-*"))) == 1
        assert len(list((smoke / "attempts").glob("interruptible-*"))) == 2
        checkpoint("STAGE1", status="PASS", plan=pin(OUT / "PLAN.json"), grading_fixture=grading,
                   first_heartbeat_awake_seconds=heartbeat["active"]["stand_in"]["awake_seconds"],
                   stand_in=finished, stand_in_unchanged=before, skipped_on_resume=resumed["skipped_on_resume"],
                   killed_and_reaped=timed, interrupted_attempt=original_attempt,
                   resumed_from_zero=resumed_attempt, resumed_cell=result["done"]["interruptible"],
                   final_result=pin(smoke / "RESULT.json"))
    except BaseException as error:
        checkpoint("STAGE1", status="FAIL", reason=repr(error))
        raise
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            child.wait(timeout=20)


if __name__ == "__main__":
    main()
