"""Run the gated 31-card follow-up on the named opened synthetic plants."""
from pathlib import Path
import sys

from ds1484_packets import replay
from es1487_gate import CAP, packet_file, root_files
from es1487_run import panel
from es1487_watch import OUT, checkpoint, initialize_clock, remaining, setup
from sc1409_replay_io import pin, read, verify

LADDER = Path("results/deckladder2_1457_20261119/PLANTS.json")
LABELS = ("en1", "fi0")


def intake(labels):
    historical = read(OUT / "PINS.json")["files"]
    verify(next(item for item in historical if item["path"] == str(LADDER)))
    cohort = read(LADDER)["sizes"]["31"]
    entries = {}
    for label in labels:
        old = cohort[label]
        packet = read(verify(old["packet"])["path"])
        answer = verify(old["key"]) if old["key"] else None
        if answer:
            assert len(replay(packet, read(answer["path"]))) == 1027
        entries[label] = dict(clause=packet_file(packet, f"deck31_{label}", 31),
                              answer=answer, archived_packet=old["packet"])
    return entries, root_files(entries, "deck31")


def stage4():
    gate = read(OUT / "STAGE3.json")
    assert gate["status"] == "PASS" and remaining() > 1400
    arm = gate["arm"]
    checkpoint("STAGE4_START", status="RUNNING", arm=arm)
    entries, timing = intake(LABELS)
    checkpoint("DECK31_INPUTS", status="PINNED", source=pin(LADDER), cases=entries, root_timing=timing)
    grades = panel("deck31", LABELS, arm, CAP, entries)
    eligible = any(row["evaluable"] and row["certificates"] > 0 for row in grades.values())
    checkpoint("DECK31", status="CERTIFIED" if eligible else "NO_CERTIFICATES", arm=arm,
               cases=grades, long_job_eligible=eligible)
    if not eligible:
        checkpoint("STAGE4", status="NO_CERTIFICATES", long_job_requested=False,
                   reason="Neither 31-card plant certified in 1,200 awake seconds.")


if __name__ == "__main__":
    setup()
    initialize_clock()
    try:
        stage4()
    except (Exception, KeyboardInterrupt) as exc:
        checkpoint("STAGE4", status="ERROR", error=repr(exc), long_job_requested=False)
        raise
