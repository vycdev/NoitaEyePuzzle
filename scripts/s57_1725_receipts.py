"""Publish the stored first decision and fix the checkpoint field collision."""
from datetime import datetime
from pathlib import Path
import sys

from ft1578_runtime import ROOT, pin, read
import s57_1725_panel as panel
import s57_1725_run as run


def recover_en0():
    path = panel.decision_path("en0")
    if path.exists():
        return
    panel.ensure_freeze()
    panel.confirm(panel.out("SEALED_INPUTS"))
    panel.locked()
    start = read(panel.out("CASE_START"))
    assert start["case"] == "en0"
    assert not any(panel.decision_path(label).exists() for label in panel.ORDER)
    tag = panel.goal("en0")
    local = run.output(tag + ".decision")
    stored = read(local)
    selected = stored["selection"]
    compact = {name: selected[name] for name in ("proposal", "first", "index", "prefix_hits", "complete")}
    compact["scores"] = [score | dict(timing=panel.timing(score["timing"])) for score in selected["scores"]]
    for name in ("handoff", "name_step"):
        compact[name] = {key: value for key, value in selected[name].items() if key != "starts"}
    case = dict(selection=compact, primary=panel.search_receipt(stored["primary"]),
                repair=panel.search_receipt(stored.get("repair")), local_decision=pin(local))
    elapsed = local.stat().st_mtime - datetime.fromisoformat(start["utc"]).timestamp()
    assert 0 < elapsed < start["full_allocation_bound"]
    run.checkpoint(path.stem, status="BLIND_DECISION", case_label="en0", tag=tag, case=case,
                   case_awake_seconds=round(elapsed, 3))
    fix = panel.out("RECEIPT_RECOVERY")
    run.checkpoint(fix.stem, status="RECOVERED_STORED_DECISION", case="en0",
                   cause="The decision receipt passed label both as the checkpoint name and as a field.",
                   correction="Use case_label as the field. Commit the result already saved by the frozen "
                              "solver and then resume in order. All preregistered code, packets, limits, "
                              "and outputs stay byte-for-byte pinned.",
                   retained_decision=pin(local))
    panel.publish("Seal the 899-letter puzzle decision for EN0", path, fix, Path(__file__).resolve())


def main():
    run.initialize()
    recover_en0()
    checkpoint = run.checkpoint

    def receipt_checkpoint(name, **fields):
        if "label" in fields:
            fields["case_label"] = fields.pop("label")
        return checkpoint(name, **fields)

    run.checkpoint = receipt_checkpoint
    commands = dict(solve=panel.solve, resume=panel.resume, grade=panel.grade, optional=panel.optional)
    for command in sys.argv[1:]:
        commands[command]()


if __name__ == "__main__":
    main()
