"""Resume only the unfinished ladder jobs after the controller exited."""

from hashlib import sha256
import subprocess

from ft1578_runtime import ROOT, environment, read, write
from ld1828_run import (
    CONTROLS, OUT, TAGS, WORK, check_clock, checkpoint, frozen_commit, launch, load, used_order,
)


def resume():
    environment(WORK / "tmp")
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not (OUT / "STAGE2.json").exists()
    settings = check_clock("2 resume")
    original = read(OUT / "STAGE2_START.json")["freeze_commit"]
    rebased = frozen_commit()
    protocol = read(OUT / "PROTOCOL.json")
    for reference in [*protocol["solver"], protocol["draws"], protocol["precheck"],
                      protocol["memory_guard"]["source"]]:
        prior = subprocess.check_output(["git", "show", f"{original}:{reference['path']}"], cwd=ROOT)
        assert sha256(prior).hexdigest() == reference["sha256"]
    progress = WORK / "ladder-progress.json"
    trials = read(progress)
    assert len(trials) == 15
    expected = [(rung, tag) for rung in ("4", "8", "16") for tag in TAGS]
    expected += [("all", tag) for tag in TAGS[:3]]
    assert [(trial["rung"], trial["tag"]) for trial in trials] == expected
    case = "ladder-all-dev-fi"
    prior = WORK / f"{case}.worker.json"
    interrupted = read(prior)
    assert interrupted["status"] == "RUNNING" and not interrupted["solutions"]
    prior.rename(WORK / f"{case}.interrupted.worker.json")
    (WORK / f"{case}.log").rename(WORK / f"{case}.interrupted.log")
    checkpoint("STAGE2_RESUME", status="RUNNING", prior_freeze_commit=original, rebased_freeze_commit=rebased,
               completed_reused=len(trials), uncredited_attempt=case,
               uncredited_checkpoint_cpu_seconds=interrupted["cpu_seconds"],
               interruption="The concurrent rebase briefly removed START.json. The controller raised TypeError and reaped its own running child. Frozen bytes matched after rebase.",
               **settings)
    schedule = read(OUT / "DRAWS.json")["cases"]
    for tag in (TAGS[-1], *CONTROLS):
        rows = schedule[tag.removesuffix("-shuffle")]["withheld"]["all"]
        if tag in CONTROLS:
            used = set(used_order(load(tag)[0]))
            rows = [x for x in rows if x in used] + sorted(used - set(rows))
        trial = launch(tag, f"ladder-all-{tag}", rows, 900, 1, True, all_used=True)
        trials.append(dict(trial, rung="all"))
        print("all", tag, trial["status"], trial["rows_left"], trial["worker_cpu_seconds"], flush=True)
        write(progress, trials)
        if trial["status"] == "AWAKE_CAP":
            checkpoint("STAGE2", status="AWAKE_CAP", trials=trials)
            return
    top = sum(row["status"] == "SOLVED" and row["rung"] == "all" and row["tag"] in TAGS for row in trials)
    clean = all(not row["witnesses"] for row in trials if row["tag"] in CONTROLS)
    checkpoint("STAGE2", status="PASS" if top >= 3 and clean else "FAIL", top_replays=top,
               controls_without_key=clean, cpu_seconds=round(sum(row["worker_cpu_seconds"] for row in trials), 3),
               trials=trials)


if __name__ == "__main__":
    resume()
