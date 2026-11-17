"""Conditional learned-start continuation; no networking or Eye input access.

Run only from the owner-requested long-job copy. Training uses one numerical
worker; the four final development warm arms use LONGJOB_WORKERS (one or two).
"""
from ls1339_precheck import *

J = ROOT / "results/learnstart_1339/generated"
J.mkdir(parents=True, exist_ok=True)
(J / ".gitignore").write_text("*\n")


def read(path):
    return json.loads(Path(path).read_text())


def progress(state, **extra):
    write(J / "PROGRESS.json", dict(state, **extra))


def run():
    assert os.environ.get("LONGJOB_NAME") == "learnstart_1339", "LONGJOB_RUNNER_REQUIRED"
    workers = int(os.environ.get("LONGJOB_WORKERS", "1"))
    assert 1 <= workers <= 2
    os.environ["LS1339_RECEIPTS"] = str(J)
    os.environ["LS1339_WEIGHTS_FREEZE"] = str(J / "WEIGHTS_FREEZE.json")
    priority()
    job_path = J / "JOB_STATE.json"
    if job_path.exists():
        job = read(job_path)
    else:
        source = read(R / "LONGJOB_TRIGGER.json")
        assert source["request_required"]
        state = read(G / "training/STATE.json")
        now = time.time()
        # Leave two hours for four 1200s arms even if only one worker is granted.
        job = dict(phase="training", started_epoch=now, deadline_epoch=now + 40 * 3600,
                   training_deadline_epoch=now + 38 * 3600,
                   training_budget_seconds=state["train_seconds"] + 38 * 3600,
                   original_samples=state["samples"], completed_arms=[], workers=workers,
                   trigger=pin(R / "LONGJOB_TRIGGER.json"))
        write(job_path, job)
    if job["phase"] == "training":
        state = read(G / "training/STATE.json")
        if state.get("longjob_started_epoch") != job["started_epoch"]:
            state["original_two_hour_deadline_epoch"] = state["deadline_epoch"]
            state["deadline_epoch"] = job["training_deadline_epoch"]
            state["longjob_started_epoch"] = job["started_epoch"]
            write(G / "training/STATE.json", state)
    if job["phase"] == "complete":
        assert (J / "RESULT.json").exists()
        return
    if job["phase"] == "training":
        from ls1339_train import train
        progress(job)
        if not (J / "TRAINING_DONE.json").exists():
            train(job["training_budget_seconds"], resume=True)
        state = read(G / "training/STATE.json")
        if time.time() < state["deadline_epoch"]:
            progress(job, interrupted=True, checkpoint_samples=state["samples"])
            raise SystemExit(130)
        freeze = dict(read(R / "WEIGHTS_FREEZE.json"), weights=pin(state["weights"]), optimizer=pin(state["optimizer"]),
                      protocol=pin(R / "TRAINING_PROTOCOL.json"), utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                      samples=state["samples"], unchanged_network=True, unchanged_warm_solver=True)
        write(J / "WEIGHTS_FREEZE.json", freeze)
        job["phase"] = "development"
        write(job_path, job)
    tags = ["en_25_NONE_1309001", "en_25_NONE_1309002", "fi_25_NONE_1309001", "fi_25_NONE_1309002"]
    # A crash after sealing an arm but before updating JOB_STATE must not
    # repeat that completed arm when the runner starts this program again.
    for tag in tags:
        seal_path = R / ("SEAL_" + tag + "_W_longjob.json")
        if tag not in job["completed_arms"] and seal_path.exists():
            seal = read(seal_path)
            assert pin(seal["output"]["path"]) == seal["output"]
            job["completed_arms"].append(tag)
    write(job_path, job)
    pending = [tag for tag in tags if tag not in job["completed_arms"]]
    for start in range(0, len(pending), workers):
        assert shutil.disk_usage(ROOT).free >= 6 * 1024**3
        assert time.time() + 1260 < job["deadline_epoch"], "INSUFFICIENT_LONGJOB_TIME"
        group = pending[start:start + workers]
        children = []
        try:
            for tag in group:
                stream = (G / "tmp" / (tag + "_longjob_controller.log")).open("w")
                child = subprocess.Popen([PY, "-B", "scripts/ls1339_solver.py", "solve", tag, "W", "W_longjob"],
                    cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
                children.append((tag, child, stream))
            for tag, child, stream in children:
                assert child.wait(timeout=1260) == 0, (tag, child.returncode)
                stream.close()
                assert (R / ("SEAL_" + tag + "_W_longjob.json")).exists()
                job["completed_arms"].append(tag)
                write(job_path, job)
                progress(job)
        finally:
            for tag, child, stream in children:
                if child.poll() is None:
                    child.kill()
                    child.wait()
                stream.close()
    from ls1339_solver import certificate, legal, independent_encrypt
    rows = []
    for tag in tags:
        seal = read(R / ("SEAL_" + tag + "_W_longjob.json"))
        assert pin(seal["output"]["path"]) == seal["output"]
        p = read(G / "inputs" / (tag + ".json"))
        truth = read(G / "evaluation" / (tag + ".json"))
        out = read(G / "outputs" / (tag + "_W_longjob.json"))
        warm = read(G / "outputs" / (tag + "_W_longjob.warm.json"))
        def metrics(candidate):
            correct = sum(x == y for a, b in zip(candidate["plaintext"], truth["plaintext"]) for x, y in zip(a, b))
            cert = certificate(p, candidate["key"], candidate["plaintext"])
            if cert:
                assert independent_encrypt(candidate["plaintext"], candidate["key"]) == p["ciphertext"]
            return dict(correct=correct, names=sum(x == y for x, y in zip(candidate["key"]["q"], truth["key"]["q"])),
                moves=sum(x == y for x, y in zip(candidate["key"]["T"], truth["key"]["T"])),
                legal_key=legal(candidate["key"], 29), exact_reencryption=cert, certified_98=cert and correct >= 1007)
        rows.append(dict(tag=tag, warm=metrics(warm), final=metrics(out), seconds=out["seconds"]))
    result = dict(status="COMPLETE", workers=workers, rows=rows, weights=read(J / "WEIGHTS_FREEZE.json"),
                  final_training=read(J / "TRAINING_DONE.json"), fresh_gate_credit=0,
                  note="Development only; four packets comprise two texts and two solver seeds. A fresh gate remains separate.")
    write(J / "RESULT.json", result)
    job["phase"] = "complete"
    write(job_path, job)
    progress(job, result="results/learnstart_1339/generated/RESULT.json")


if __name__ == "__main__":
    run()
