"""Use time left after the first schedule for previously unstarted exact searches."""
import c43_1735_runtime as rt
from c43_1735_inputs import pair
from c43_1735_run import grade_from_spec, revise, rule_width
import ld1719_runtime as ladder


def remaining_runs():
    import ld1719_pipeline as pipeline

    rt.start()
    end = ladder.hard_end() - 360
    stage = rt.read(rt.OUT / "STAGE3.json")
    assert stage["status"] in ("COMPLETE", "AWAKE_LIMIT") and stage["decision"] == "DID_NOT_PASS"
    rt.bind()
    intake = rt.read(rt.OUT / "OPENED_INPUTS.json")
    en, fi = intake["plant_order"]
    results, skipped = {}, {}

    def schedule(label, plant, selection, *, menu_cpu=0):
        if end - rt.awake() <= 60:
            skipped[label] = "Fewer than 60 awake seconds before the closeout reserve"
            return
        paths = pair(intake["inputs"][plant])
        started = rt.awake()

        def global_watchdog(entry, args, name, cap, _):
            # Give the native engine its usual allocation. The outer watchdog
            # also enforces the remaining experiment-wide deadline.
            effective = min(cap, end - rt.awake() - 2)
            timing = rt.launch(entry, args, name, effective, end)
            return timing | dict(nominal_engine_cap_awake_s=cap,
                                 available_before_closeout_s=effective)

        pipeline.frozen.launch = global_watchdog
        try:
            primary = pipeline.primary(label, paths, selection, started + 1805)
        finally:
            pipeline.frozen.launch = rt.launch
        assert primary["expected_cap"] == primary["timing"]["nominal_engine_cap_awake_s"] == 1800
        outcome = grade_from_spec(label, paths, dict(primary=primary, menu_cpu_s=menu_cpu),
                                  intake["answer_commitments"][plant])
        if primary["status"] == "TIME_CAP" and primary["timing"]["cap_awake_seconds"] < 1800:
            outcome["status"] = "GLOBAL_TIME_LIMIT"
        results[label] = outcome
        rt.checkpoint("TAIL", status="IN_PROGRESS", results=results, skipped=skipped)

    assert not (rt.OUT / "TAIL.json").exists()
    for tag in (fi, en):
        if tag in stage["frozen"] or tag not in stage["proposals"]:
            continue
        chosen = rt.read(rt.at(stage["proposals"][tag]["pin"]))
        schedule(f"{tag}.frozen-tail", tag, chosen)

    current = rt.read(rt.output(f"{en}.m43.case"))
    if ("v2" not in current and current.get("handoff", {}).get("status") == "IMPROVED"
            and not stage["m43"][en]["grade"]["qualifying"]):
        label = f"{en}.m43-v2-tail"
        paths = pair(intake["inputs"][en])
        existing_menu = rt.output(f"{en}.m43.v2.menu")
        if existing_menu.is_file():
            chosen, menu = revise(f"{en}.m43.v2", paths, current["handoff_selection"], end,
                                  hidden_width=rule_width())
            schedule(label, en, chosen, menu_cpu=menu["timing"]["cpu_seconds"])
        else:
            skipped[label] = "Revised menu was not prepared in the main schedule"

    return rt.checkpoint("TAIL", status="COMPLETE", results=results, skipped=skipped,
                         parent=rt.pin(rt.OUT / "STAGE3.json"), closeout_reserve_awake_s=360)


if __name__ == "__main__":
    remaining_runs()
