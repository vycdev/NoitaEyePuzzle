"""Use any time returned by the completed 960 shuffle for a deferred 960 arm."""
import shutil

from fm1577_common import ROOT, read
from sf1593_pins import OUT, PLANTS, checkpoint, verify
from sf1593_run import RUN_MARGIN, additional_crib, available, bind_pinned_chooser, run_plant


def finish():
    path = OUT / "STAGE3.json"
    initial = read(path)
    control = initial.get("matched_control") or {}
    # A completed, silent 960 control satisfies the same frozen requirement
    # for all remaining 960 trials. No grading informs solver settings.
    if not initial["status"].endswith("-960") or "-shuffle-960" not in control.get("tag", ""):
        return
    if read(ROOT / control["grade"]["path"])["status"] != "SILENT":
        return
    deferred = {item["tag"]: item for item in initial["dropped"]
                if item["tag"].endswith("-960") and item["reason"] == "plant and mandatory null reserve"}
    if not deferred or available() < 1800+RUN_MARGIN:
        return
    frozen = read(OUT / "STAGE1.json")
    for spec in frozen["source"] + [frozen["plan"]]:
        verify(ROOT / spec["path"], spec)
    backup = OUT / "STAGE3_BEFORE_RECLAIM.json"
    assert not backup.exists()
    shutil.copyfile(path, backup)

    bind_pinned_chooser()
    rungs = initial["rungs"]
    reran = []
    for plant in PLANTS:
        tag = f"{plant}-960"
        if tag not in deferred or available() < 1800+RUN_MARGIN:
            continue
        assert rungs["899"]["rows"][plant]["qualifies"] is False
        additional_crib(plant)
        row = run_plant(tag, frozen["remedy"])
        rungs["960"]["rows"][plant] = row
        rungs["960"]["tested"] += 1
        rungs["960"]["qualifying"] += int(row["qualifies"])
        rungs["960"]["added_qualifying"] += int(row["qualifies"])
        reran.append(tag)
    dropped = [row for row in initial["dropped"] if row["tag"] not in reran]
    checkpoint("RUNG_960_RECLAIM", status="GRADED", reran=reran, remaining_drops=dropped,
               **rungs["960"])
    count = rungs["960"]["qualifying"]
    checkpoint("STAGE3", status=f"PANEL-{count}of4-960", rungs=rungs, dropped=dropped,
               matched_control=control, reclaimed_null_reserve=reran,
               initial_checkpoint=str(backup.relative_to(ROOT)))


if __name__ == "__main__":
    finish()
