"""Validate eligible remedy key sets and compare their EN0 search times."""
from fm1577_common import read, write
from wl1585_cases import TRUE, clamped, relpin
from wl1585_runtime import OLD, OUT, ROOT, WORK, begin, launch, setup, stamp
from wl1585_stage1 import qualify, seal, task


def certified(row):
    return row["timing"]["status"] == "SAT" and "certificate" in row


def main():
    setup()
    cause = read(OUT / "STAGE1.json")["status"]
    begin("STAGE2", cause=cause)
    if cause == "PASSAGE-CAUSE":
        stamp("STAGE2", status="SKIPPED_PASSAGE_CAUSE", selected_arm="baseline",
              arms={arm: {"status": "SKIPPED_BY_PROTOCOL"} for arm in ("R1", "R2", "R3")})
        return
    assert relpin(OUT / "PLAN.md") == read(OUT / "FREEZE.json")["protocol"]
    definitions = ("coordinates", "facts", "filter", "worker", "toys")
    stamp("REMEDY_FREEZE", status="FROZEN", scripts=[relpin(ROOT / "scripts" / f"wl1585_{name}.py")
                                                    for name in definitions])
    begin("REMEDY_TOYS")
    packet = WORK / "packets/en0-true.json"
    toy_tasks = [(f"toys-{arm}", 240, "wl1585_toys.py", [arm, packet],
                  WORK / "runs" / f"toys-{arm}.json") for arm in ("R1", "R2")]
    timings = launch(toy_tasks)
    toy_results = {arm: dict(timing=timing, result=read(task_[-1]) if task_[-1].exists() else {})
                   for arm, task_, timing in zip(("R1", "R2"), toy_tasks, timings, strict=True)}
    stamp("REMEDY_TOYS", status="COMPLETE", arms=toy_results)
    by_arm = {}
    arms = []
    for arm, toy in toy_results.items():
        if toy["timing"]["status"] != "PASS":
            by_arm[arm] = dict(status="TOY_FAILED", toy=toy["timing"])
            continue
        assert toy["result"]["base_keys"] == 42 and toy["result"]["base_trials"] == 12
        if arm == "R1":
            audit = toy["result"]["ordering_audit"]
            assert audit["differing_full_incidence"], audit
        arms.append(arm)
    if arms:
        begin("REMEDY_EN0", arms=arms, cap=1800)
        packet = clamped("en0", TRUE["en0"])
        specs = [task(f"en0-{arm}", packet, 1800, "R2-check" if arm == "R2" else arm) for arm in arms]
        timings = launch(specs)
        for arm, spec, timing in zip(arms, specs, timings, strict=True):
            row = seal(spec, timing, "en0", TRUE["en0"], arm)
            facts = row["solver"].pop("added_facts", [])
            if facts:
                path = OUT / "R2_EN0_FACTS.json"
                write(path, facts)
                row["facts"] = relpin(path)
            by_arm[arm] = dict(status=timing["status"], run=row)
        stamp("SEAL_REMEDIES", runs=by_arm)
        for item in by_arm.values():
            if "run" in item:
                qualify(item["run"], OLD / "answers/en0.json")
    by_arm["R3"] = dict(status="INELIGIBLE", reason="R1 has a coordinate-order CNF incidence witness.")
    passing = [(arm, item["run"]["timing"]["awake_seconds"]) for arm, item in by_arm.items()
               if "run" in item and certified(item["run"])]
    selected = min(passing, key=lambda item: item[1])[0] if passing else "baseline"
    stamp("STAGE2", status="CERTIFIED" if passing else "NO_REMEDY_CERTIFICATE",
          selected_arm=selected, passing=[item[0] for item in passing], arms=by_arm)


if __name__ == "__main__":
    main()
