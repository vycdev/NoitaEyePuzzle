"""Run the paired synthetic gate and verify sealed outputs before grading."""
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from tp1564_runtime import (ARCHIVE, CAP, HARD, OUT, RESERVE, WORK, awake, batch,
                            checkpoint, pin, read, start, verify, worker)
from tp1564_cohort import NULL, PILOT, PLANTS
from tp1564_preflight import ARMS
import ug1560_decode as frozen

LONG_CPU = 3600
LONG_WALL = 4500


def case_spec(label):
    cohort = read(OUT / "COHORT.json")
    if label == PILOT:
        return cohort["pilot"]
    if label == NULL:
        return cohort["null"]
    return cohort["plants"][label]


def tie_path(label):
    return Path(verify(case_spec(label)["tie_derivation"]["ties"])["path"])


def run(label, name, tied, cap=CAP):
    packet, root = (Path(verify(case_spec(label)[field])["path"]).resolve()
                    for field in ("packet", "root"))
    output = WORK / "outputs" / f"{name}.json"
    assert not output.exists(), output
    ties = tie_path(label).resolve() if tied else "-"
    return worker(name, cap, "solve" if cap == CAP else "extended",
                  packet, root, output.resolve(), 0, 0, ties, snapshot=output)


def solve_batch(rows, cap=CAP):
    timings = batch([run(label, name, tied, cap) for label, name, tied in rows])
    return {name: frozen.select(label, name, timings[name], tie_path(label) if tied else None)
            for label, name, tied in rows}


def seal_pin(name):
    return pin(OUT / f"{name.upper()}_SEAL.json")


def grade(name, label):
    result = frozen.evaluate(frozen.verify_seal(name), case_spec(label))
    kind = "read" if result["read"] else "muddle" if result["certificates"] else "wall"
    if not result["evaluable"]:
        kind = "incomplete"
    return dict(result, classification=kind, planted_text_in_pool=result["best_correct"] == 1027)


def silent(row):
    return row["evaluable"] and row["pick"] is None


def stage2():
    frozen.case_spec = case_spec
    revision = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    protocol = read(OUT / "PREFREEZE.json")
    for record in [protocol["plan"], protocol["sources"], *protocol["wrapper"],
                   *(pin(OUT / name) for name in ("COHORT.json", "PLAN.md", "PREFREEZE.json",
                                                "STAGE0.json", "STAGE1.json", "PINS.json"))]:
        path = Path(verify(record)["path"])
        published = subprocess.check_output(["git", "show", f"{revision}:{path}"], timeout=30)
        assert path.read_bytes() == published, path
    settings = read(OUT / "PINS.json")
    for record in [*settings["frozen"].values(), *settings["assets"].values(),
                   *settings["blind_binaries"].values(), settings["exporter"]]:
        verify(record)
    assert awake() + 5 * CAP + 30 < start() + HARD - RESERVE
    checkpoint("STAGE2_START", status="RUNNING", published_revision=revision)
    solve_batch([(PILOT, PILOT, True), (NULL, NULL, True)])
    pilot, null = grade(PILOT, PILOT), frozen.verify_seal(NULL)
    checkpoint("STAGE2", status="PILOT_PASS" if pilot["read"] else "PILOT_STOP",
               pilot=pilot, null=null, null_silent=silent(null),
               seals=[seal_pin(PILOT), seal_pin(NULL)])


def stage3():
    frozen.case_spec = case_spec
    assert read(OUT / "STAGE2.json")["status"] == "PILOT_PASS"
    assert awake() + 4 * CAP + 30 < start() + HARD - RESERVE
    checkpoint("STAGE3_START", status="RUNNING", order=PLANTS)
    names = []
    for tag in PLANTS:
        pair = [(tag, f"{tag}-{arm}", arm == "tied") for arm in ARMS]
        solve_batch(pair)
        seals = [seal_pin(name) for _, name, _ in pair]
        names.extend(name for _, name, _ in pair)
        checkpoint(f"STAGE3_{tag.upper()}", status="SEALED", seals=seals)
    checkpoint("STAGE3", status="SEALED", seals=[seal_pin(name) for name in names],
               answers_opened=False)


def paired(rows):
    counts = dict(both=0, tied_only=0, untied_only=0, neither=0, unmeasured=0)
    for row in rows.values():
        t, u = row["tied"], row["untied"]
        if t is None or u is None:
            counts["unmeasured"] += 1
        else:
            counts[{(True, True): "both", (True, False): "tied_only",
                    (False, True): "untied_only", (False, False): "neither"}[t, u]] += 1
    return counts


def stage4():
    frozen.case_spec = case_spec
    manifest = read(OUT / "STAGE3.json")
    assert manifest["status"] == "SEALED" and not manifest["answers_opened"]
    pilot_stage = read(OUT / "STAGE2.json")
    for record in [*manifest["seals"], *pilot_stage["seals"]]:
        verify(record)
    for tag in PLANTS:
        for arm in ARMS:
            frozen.verify_seal(f"{tag}-{arm}")
    null = frozen.verify_seal(NULL)
    checkpoint("STAGE4_START", status="VERIFIED_ALL_OUTPUT_SEALS")
    plants = {tag: {arm: grade(f"{tag}-{arm}", tag) for arm in ARMS} for tag in PLANTS}
    arms = {}
    for arm in ARMS:
        graded = [row[arm] for row in plants.values()]
        reads = sum(row["read"] for row in graded)
        wrong = sum(row["wrong_pick"] for row in graded)
        complete = null["evaluable"] and all(row["evaluable"] for row in graded)
        passed = reads >= 3 and not wrong and silent(null)
        verdict = f"{arm.upper()}330-{'PASS' if passed else 'FAIL'}" if complete else "UNGRADED"
        arms[arm] = dict(reads=reads, wrong_picks=wrong, verdict=verdict)
    fresh = {tag: {arm: row["read"] if row["evaluable"] else None
                   for arm, row in result.items()} for tag, result in plants.items()}
    counts = paired(fresh)
    paired_verdict = "UNGRADED" if counts["unmeasured"] else (
        "TIES-HELP" if counts["tied_only"] and not counts["untied_only"] else
        "TIES-HURT" if counts["untied_only"] and not counts["tied_only"] else "TIES-EVEN")
    old_grade = read(ARCHIVE / "STAGE4.json")["plants"]
    old_pair = read(ARCHIVE / "STAGE5.json")["rows"]
    historical = {tag: {arm: old_pair[tag]["runs"][arm]["read"] for arm in ARMS}
                  for tag in ("en0", "en1")}
    historical.update(fi0=dict(tied=pilot_stage["pilot"]["read"], untied=old_grade["fi0"]["read"]),
                      fi1=dict(tied=None, untied=old_grade["fi1"]["read"]))
    pooled = paired(dict(fresh, **{f"1560-{tag}": row for tag, row in historical.items()}))
    checkpoint("STAGE4", status=arms["tied"]["verdict"], arms=arms, paired_verdict=paired_verdict,
               fresh_counts=counts, pooled_counts=pooled, historical_pairs=historical,
               historical_notes="EN reruns opened; FI0 tied is today's opened pilot; FI1 tied unmeasured.",
               plants=plants, null=null, null_silent=silent(null), eye_input_used=False,
               draw_seed_reveal=read(WORK / "sealed/master-seed.json")["draw_seed"])


def stage5():
    frozen.case_spec = case_spec
    decision = read(OUT / "STAGE4.json")
    missed = [tag for tag in PLANTS if all(decision["plants"][tag][arm]["classification"]
                                         in ("wall", "muddle") for arm in ARMS)][:2]
    checkpoint("STAGE5_START", status="CHECKING_BUDGET", eligible=missed)
    if not missed:
        checkpoint("STAGE5", status="NO_BOTH_ARM_MISSES", gate_credit=0)
        return
    available = int(start() + HARD - RESERVE - awake()) - 20
    wall = min(LONG_WALL, available)
    if wall < 4000:
        checkpoint("STAGE5", status="DROPPED", gate_credit=0,
                   reason="Too little awake time for the CPU-budgeted diagnostic and closeout",
                   available_awake_seconds=available)
        return
    checkpoint("STAGE5_LAUNCH", status="RUNNING", plants=missed, cpu_budget=LONG_CPU, wall_cap=wall)
    solve_batch([(tag, f"{tag}-long", False) for tag in missed], cap=wall)
    rows = {tag: grade(f"{tag}-long", tag) for tag in missed}
    for row in rows.values():
        row["cpu_budget_or_terminal"] = row["timing"]["cpu_seconds"] >= LONG_CPU or (
            row["evaluable"] and row["status"] != "CAPPED")
    checkpoint("STAGE5", status="REPORT_ONLY", cpu_budget=LONG_CPU, gate_credit=0, plants=rows)


if __name__ == "__main__":
    actions = [stage2, stage3, stage4, stage5] if sys.argv[1:] == ["all"] else {
        f"stage{i}": [globals()[f"stage{i}"]] for i in range(2, 6)
    }[sys.argv[1]]
    for action in actions:
        try:
            action()
            if action is stage2 and read(OUT / "STAGE2.json")["status"] != "PILOT_PASS":
                break
        except Exception as error:
            checkpoint(f"{action.__name__.upper()}_ERROR", status="STOPPED", error=repr(error))
            raise
