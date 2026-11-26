"""Clock and supervised entry points for synthetic W4 suffix experiments."""

from functools import cache
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
import wl1796_run as old
from se1731_panel import checked, confirm_pushed

WORK = ROOT / "generated/lazysuffix_1812"
OUT = ROOT / "results/lazysuffix_1812_20261126"
LIMIT = 12600
STAGE_LIMITS = {0: 1200, 1: 2700, 2: 4500}
DEADLINE = None


@cache
def start_receipt():
    """Keep the active clock available if Git temporarily replaces receipts."""
    return read(OUT / "START.json")


def remaining():
    start = start_receipt()["start_awake"]
    return min(start + LIMIT, DEADLINE or float("inf")) - awake()


def checkpoint(label, **fields):
    elapsed = awake() - start_receipt()["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)


def begin(stage):
    global DEADLINE
    free = free_disk()
    started = awake()
    if stage == 0:
        started = start_receipt()["start_awake"]
    if stage in STAGE_LIMITS:
        if stage > 0:
            # Implementation time belongs to Stage 1 and starts after the precheck.
            if stage == 1:
                started = read(OUT / "STAGE0.json")["end_awake"]
        DEADLINE = started + STAGE_LIMITS[stage]
    else:
        DEADLINE = None
    assert remaining() > 0
    checkpoint(f"STAGE{stage}_START", status="RUNNING", free_disk_bytes=free,
               stage_start_awake=started, stage_deadline_awake=DEADLINE)


def configure():
    environment(WORK / "tmp")
    with patch.multiple(old, WORK=WORK, OUT=OUT, remaining=remaining, checkpoint=checkpoint):
        runner, runtime = old.configure()
    command = runtime.stock.frozen.command

    def local_command(phase, cap, *args):
        argv = command(phase, cap, *args)
        argv[argv.index(str(Path(old.__file__).resolve()))] = str(Path(__file__).resolve())
        return argv

    runtime.stock.frozen.command = local_command
    return runner, runtime


def stage0(runner, runtime):
    import na1790_panel as control
    from nj1775_model import bank
    from lw1780_data import grade

    begin(0)
    old_paths = old.WORK, old.OUT
    from wl1796_run import PRIOR
    assert len(read(PRIOR / "BUILD.json")["files"]) == 18
    historical_control = control.control

    def fresh(active):
        cuts = read(old_paths[1] / "OPENED_PROTOCOL.json")["cuts"]
        assert sum(cuts) == 600
        with patch.multiple(control, Random=lambda seed: Random(seed + 16)),                 patch.object(active, "CUTS", cuts):
            return historical_control(active)

    with patch.multiple(old, WORK=WORK, OUT=OUT, HARD_SECONDS=LIMIT,
                        checkpoint=checkpoint, remaining=remaining),             patch.object(control, "control", fresh):
        old.stage0(runner, runtime)
    precheck = read(OUT / "STAGE0.json")
    assert len(read(OUT / "BUILD.json")["assets"]) == 18
    decision = old_paths[1] / "DECISION_opened-fi0.json"
    reference = read(decision)
    revision = confirm_pushed(decision)
    seal = old_paths[1] / "OPENED_PACKETS.json"
    assert confirm_pushed(seal) == reference["packet_commit"]
    answer = checked(read(seal)["answers"]["opened-fi0"])
    assert read(seal)["packets"]["opened-fi0"] == reference["packet"]
    replay = grade(read(checked(reference["packet"])), read(checked(reference["witness"])), read(answer))
    assert replay["messages"] == 9 and replay["correct"] == 1027
    checkpoint("REPLAY1796_FI", status="PASS", decision_commit=revision, grade=replay,
               packet=reference["packet"], witness=reference["witness"])
    assert remaining() > 0
    checkpoint("STAGE0", status="PASS", code_count=precheck["code_count"], asset_count=18,
               free_disk_bytes=free_disk(), freeze_commit=precheck["freeze_commit"],
               known_key=precheck["known_key"] | {"supplied": 600},
               replay_en=pin(OUT / "REPLAY720.json"), replay_fi=pin(OUT / "REPLAY1796_FI.json"),
               ledger=dict(exact_repeat="1784 inherits symbolic lazy suffix paths from PrefixReplay",
                           new_twist="Shrink row domains through anchored suffix windows and prioritize common-row release",
                           parked_proposal="1793 ANONRARE NEXT, no completed implementation in that run"),
               end_awake=awake())


def worker(limit, phase, *args):
    if phase == "lazy":
        from ls1812_search import worker as search
        search(int(limit), *args)
    else:
        with patch.object(old, "WORK", WORK):
            old.worker(limit, phase, *args)


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "worker":
        worker(*sys.argv[2:])
    else:
        try:
            if action == "stage0":
                stage0(*configure())
            else:
                from ls1812_panel import main
                main(action)
        except Exception as error:
            checkpoint(action.upper(), status="STOPPED", error=repr(error))
            raise
