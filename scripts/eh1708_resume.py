"""Continue the frozen pilot after successful preparation tripped the thread sampler."""
import signal
import subprocess

import eh1708_run as job
from ft1578_runtime import ROOT, awake, pin, read, throw_interrupt, verify


def resume():
    publication = read(job.OUT / "STAGE2.json")
    original_start = read(job.OUT / "STAGE3_START.json")
    assert publication["status"] == "PUBLISHED" and original_start["status"] == "CLOCK_CHECKED"
    assert not (job.OUT / "STAGE3_PROGRESS.json").exists()
    frozen = read(job.OUT / "FREEZE.json")
    verify(publication["freeze"])
    subprocess.run(["git", "merge-base", "--is-ancestor", publication["commit"], "origin/main"],
                   cwd=ROOT, check=True)
    for spec in frozen["frozen_dependencies"]:
        verify(spec)
    deadline = original_start["deadline_awake"]
    assert awake() < deadline
    timing = read(job.file("fresh-inputs", "timing.json"))
    prep_path = job.file("fresh-inputs", "json")
    preparation = read(prep_path)
    assert timing["returncode"] == 0 and timing["reaped"] and timing["watchdog"] is None
    assert timing["peak_sampled_threads"] == 3 and preparation["known_key_roundtrip"]
    assert timing["finished_utc"] > publication["utc"]
    verify(preparation["source"])
    for start in preparation["starts"]:
        for spec in start["inputs"]:
            verify(spec)
    job.checkpoint("STAGE3_RESUME", status="REUSED_PREPARATION",
                   reason="The supervisor's thread assertion fired after successful preparation and reap",
                   preparation=pin(prep_path), timing=timing, original_deadline_awake=deadline,
                   frozen_commit=publication["commit"], replacements=0)

    launch = job.prepare

    def use_preparation(label, action, end, cap, *args):
        if label == "fresh-inputs":
            assert action == "fresh" and end == deadline
            return preparation, timing
        return launch(label, action, end, cap, *args)

    def use_original_clock(stage, cap):
        assert stage == 3 and cap == frozen["budgets_awake_seconds"]["total_pilot"]
        return deadline

    job.prepare = use_preparation
    job.begin = use_original_clock
    job.published = lambda commit: frozen if commit == publication["commit"] else None
    job.stage3(publication["commit"])


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, throw_interrupt)
    resume()
