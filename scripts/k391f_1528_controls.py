"""Audit the published 391-letter Noita grade and run its truth-removed views."""
from pathlib import Path
import shutil

import k391_1525_fresh as fresh
import k391_1525_pins as pins
import k391_1525_run as experiment
from sc1409_replay_io import pin, read, verify


OUT = Path("results/known391f_1528_20261120")
WORK = fresh.WORK / "step1528" / "controls"
run, watch, previous = experiment.run, experiment.watch, experiment.previous
MINIMUM = experiment.inputs.MINIMUM
TOTAL = experiment.inputs.TOTAL


def published(name):
    path = fresh.OUT / f"{name}.json"
    run.published(path)
    return path


def revision(path):
    return run.git("log", "-1", "--format=%H", "origin/main", "--", path).decode().strip()


def selected(row, packet, key):
    if row is None:
        return None
    witness = read(verify(row["witness"])["path"])
    flat = experiment.replay(packet, witness)
    residual = [i for i, (a, b) in enumerate(zip(flat, experiment.replay(packet, key), strict=True))
                if a != b]
    assert len(flat) == TOTAL and len(packet["ciphertext"]) == 9
    assert row["correct"] == TOTAL - len(residual)
    assert row["residual_positions"] == residual and row["residuals_certified"] == len(residual)
    return dict(correct=row["correct"], exact_messages=9, certified_residuals=len(residual),
                text_sha256=row["text_sha256"])


def resources(union, roots, repairs):
    return [*roots["timing"].values(),
            *(arm["timing"] for case in union["cases"].values() for arm in case.values()),
            *(row["timing"] for row in repairs.values() if row["timing"] is not None)]


def kept_pools(union, decisions, repair_seal, pin_decisions):
    groups = dict(
        union_snapshots=[arm["output"] for case in union["cases"].values()
                         for arm in case.values() if arm["output"]],
        union_decisions=[*decisions["files"].values(),
                         *(row["C1"]["witness"] for row in decisions["cases"].values() if row["C1"])],
        pinned_snapshots=[row["output"] for row in repair_seal.values() if row["output"]],
        pinned_inputs=[row["pins"] for row in repair_seal.values()],
        pinned_decisions=[row["selected"]["witness"] for row in pin_decisions.values() if row["selected"]],
    )
    files = {spec["path"]: verify(spec) for group in groups.values() for spec in group}
    assert all(Path(path).resolve().is_relative_to(fresh.WORK.resolve()) for path in files)
    return dict(groups=groups, files=len(files), bytes=sum(row["bytes"] for row in files.values()))


def main():
    experiment.setup()
    preflight = read(OUT / "PREFLIGHT.json")
    previous.start = lambda: dict(awake_clock=preflight["start_awake_clock"], hard_seconds=preflight["hard_seconds"])
    assert previous.remaining() > 0 and shutil.disk_usage(WORK.parent).free >= 6 * watch.GIB
    union_path, decisions_path = published("FRESH_SEAL"), published("FRESH_DECISIONS")
    pins_path, pin_decisions_path = published("FRESH_PINS_POOLS"), published("FRESH_PINS_DECISIONS")
    grade_path = published("STAGE3")
    seals = dict(union=revision(union_path), pins=revision(pins_path), grade=revision(grade_path))
    assert revision(decisions_path) == seals["union"] and revision(pin_decisions_path) == seals["pins"]
    assert len(set(seals.values())) == 3 and all(seals.values())
    run.git("merge-base", "--is-ancestor", seals["union"], seals["pins"])
    run.git("merge-base", "--is-ancestor", seals["pins"], seals["grade"])
    assert read(published("FRESH_GRADE_START"))["evaluator_unopened_before_remote_seals"]
    union, union_decisions = read(union_path), read(decisions_path)
    decisions = union_decisions["cases"]
    repair_seal, pin_decisions = read(pins_path)["cases"], read(pin_decisions_path)["cases"]
    grade = read(grade_path)
    assert grade["exact_packet_regeneration"] and grade["status"] in ("PASS", "FAIL", "INCOMPLETE")
    roots = read(published("FRESH_ROOTS"))
    packets, keys, _, attempts = fresh.build_packets(read(fresh.PLAN))
    sealed = read(fresh.PACKETS)
    assert packets == sealed["cases"] and attempts == sealed["null_attempts"]
    assert {tag: fresh.generator.digest(key) for tag, key in keys.items()} == sealed["answer_sha256"]

    rows = {}
    for tag, result in grade["combined"].items():
        base = grade["union"]["cases"][tag]
        repair = grade["after_pins"].get(tag)
        c1 = selected(base["C1"], packets[tag], keys[tag])
        final = selected(result["pick"], packets[tag], keys[tag])
        rows[tag] = dict(arms=base["arms"], union_best=base["best_correct"], union_distinct=base["distinct"],
                         union_c1=c1, union_c1_rule=base["C1_rule"], union_miss=base["miss"],
                         pin_grade=repair, after_pins_best=result["best"], after_pins_pick=final,
                         after_pins_miss=result["miss"], wrong_pick=result["wrong_pick"], passed=result["passed"])
        assert bool(final and final["correct"] >= MINIMUM) == result["passed"]
        assert result["wrong_pick"] == bool(final and not result["passed"])
    null = fresh.generator.NULL
    shuffle = grade["union"]["cases"][null]
    shuffle_repair = grade["after_pins"].get(null)
    assert grade["selected_passes"] == sum(row["passed"] for row in rows.values())
    assert grade["wrong_picks"] == sum(row["wrong_pick"] for row in rows.values())
    assert not grade["null_silent"] or (shuffle["evaluable"] and shuffle["certificates"] == 0
                                       and shuffle["C1"] is None)

    # Reuse the frozen control on cases for which a pinned child actually ran.
    views = pins.available_views(roots["cases"], union, decisions)
    assert set(views) == set(repair_seal) == set(pin_decisions)
    repairs = pins.Repair({tag: view for tag, view in views.items() if repair_seal[tag]["timing"] is not None},
                          repair_seal, pin_decisions, {})
    experiment.OUT = pins.OUT = watch.OUT = OUT
    pins.WORK = run.WORK = watch.WORK = WORK
    run.environment()
    omitted = []
    controls = {}
    if previous.remaining() > watch.RESERVE + 90:
        with previous.deadline(previous.remaining() - 45):
            controls, omitted = pins.truth_removed(repairs, keys, fresh.SOLVER)
    else:
        omitted = list(repairs.views)
    control_wrong = sum(row["wrong_pick"] for row in controls.values())
    shuffle_pick = shuffle_repair["pick"] if shuffle_repair else shuffle["C1"]
    wrong = grade["wrong_picks"] + int(shuffle_pick is not None) + control_wrong
    verdict = "FAIL" if wrong else grade["status"]
    timings = resources(union, roots, repair_seal)
    control_pools = OUT / "TRUTH_REMOVED_POOLS.json"
    if control_pools.is_file():
        timings.extend(row["timing"] for row in read(control_pools)["cases"].values() if row["timing"] is not None)
    assert all(t["reaped"] for t in timings)
    watch.checkpoint("KEPT_POOLS", status="VERIFIED", **kept_pools(union, union_decisions, repair_seal, pin_decisions))
    watch.checkpoint("GRADE", status=verdict, handed_off_grade=grade["status"], seals=seals,
                     cases=rows, shuffle=shuffle, shuffle_after_pins=shuffle_repair,
                     plant_passes=grade["selected_passes"], wrong_picks=wrong, shuffle_silent=grade["null_silent"],
                     truth_removed=controls, truth_removed_omitted=omitted, truth_removed_wrong_picks=control_wrong,
                     no_pins=[tag for tag in views if tag not in repairs.views],
                     resources=dict(children=len(timings), workers=2, all_reaped=True,
                                    peak_rss_bytes=max(t["peak_rss_bytes"] for t in timings),
                                    min_launch_free_bytes=min(t["free_bytes_before"] for t in timings),
                                    watchdogs=[dict(command=t["command"], reason=t["watchdog"])
                                               for t in timings if t["watchdog"]]),
                     original_grade=pin(grade_path))


if __name__ == "__main__":
    main()
