"""Advance MISSTRACE29 from opened-root qualification to its selected remedy."""
from pathlib import Path
import subprocess

from mt1529_common import (
    OUT, ROOT, SCRIPTS, WORK, batch, checkpoint, git, job, read, remaining, setup,
)


def publish(paths, message):
    git("add", *paths)
    subprocess.run(
        [str(Path.home() / "eyeloop/venv/bin/python"), "-B", "scripts/check_artifact_budget.py"],
        cwd=ROOT, timeout=60, check=True
    )
    git("commit", "-m", message)
    for _ in range(4):
        if subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, timeout=60).returncode == 0:
            return
        git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Could not publish after rebasing on origin/main")


def run():
    from mt1529_ladder import ladder
    from mt1529_native import build
    from mt1529_roots import qualify

    if not (OUT / "STAGE0.json").is_file():
        qualify()
    if not (OUT / "TRACE_BUILD.json").is_file():
        build()
    if not (OUT / "STAGE1.json").is_file():
        ladder()
    selection = read(OUT / "STAGE1.json")["selection"]
    if not selection:
        return
    if not (OUT / "DEV_PLAN.json").is_file():
        checkpoint("DEV_SOURCE_START", status="RESERVING", remedy=selection)
        attempts = batch([job("reserve-dev", 720,
                              lambda _: [SCRIPTS / "mt1529_sources.py", "reserve"], solver=True)])
        if not (OUT / "DEV_PLAN.json").is_file():
            checkpoint("STAGE2", status="SOURCE_RESERVATION_OR_TIME_STOP", selected=selection, timing=attempts)
            return
    plan = OUT / "DEV_PLAN.json"
    head_paths = git("ls-tree", "--name-only", "origin/main", "--", plan.relative_to(ROOT))
    if not head_paths:
        paths = [*OUT.glob("*.json"), *SCRIPTS.glob("mt1529_*")]
        publish(paths, "Commit the Noita remedy’s new development seeds and sources")
    if not (OUT / "DEV_INPUTS.json").is_file():
        from mt1529_sources import generate
        generate(read(plan))
    if remaining() <= 1200 + 180:
        checkpoint("STAGE2", status="TIME_LIMIT_BEFORE_SOLVER", selected=selection)
        return
    if not (OUT / "STAGE2.json").is_file():
        from mt1529_compare import compare
        compare()


if __name__ == "__main__":
    setup()
    run()
