"""Seal and grade the hybrid puzzle panel using step 1509's selector."""
from pathlib import Path
import sys

from hy1497_io import pin, read, verify
from hy1497_run import publish, published
import hy3025_eval as evaluator
import hy3025_run as launcher
from hy3025b_run import OUT, WORK, inputs, original_freeze, run_searches, setup

SECONDARY_RESERVE = 900


def publish_files(paths, message, evidence):
    commit_path = OUT / evidence
    publish([*paths, commit_path], message)
    published(commit_path)


def solve_panel(stage, entries, order, arms, cap, solver=None):
    prefix = stage.upper()
    seals = {}
    for tag in order:
        path = OUT / f"{prefix}_{tag}_PAIR.json"
        if path.exists():
            pair = read(path)["arms"]
            assert tuple(pair) == tuple(arms)
            for row in pair.values():
                if row["output"]:
                    verify(row["output"])
        else:
            if launcher.remaining() < cap + launcher.RESERVE + 30:
                break
            pair = run_searches(stage, tag, entries[tag], arms, cap, solver)
            launcher.checkpoint(path.stem, status="REAPED", arms=pair)
        seals[tag] = pair
    seal = prefix + "_SEAL.json"
    if not (OUT / seal).exists():
        launcher.checkpoint(Path(seal).stem, status="SEALED", cases=seals)
        publish_files([OUT / f"{prefix}_START.json", Path("scripts/hy3025b_panel.py"),
                       *(OUT / f"{prefix}_{tag}_PAIR.json" for tag in seals)],
                      f"Seal {stage} 30-card Noita hybrid puzzle pools", seal)
    else:
        published(OUT / seal)
        assert read(OUT / seal)["cases"] == seals
    return seals


def grade_panel(stage, entries, seals, plants, shuffle, archive=None, reveal=None):
    prefix = stage.upper()
    published(OUT / f"{prefix}_SEAL.json")
    evaluator.WORK = WORK
    inputs_by_case, decisions, files = {}, {}, {}
    for tag, pair in seals.items():
        stats, pools, decisions[tag], files[tag] = evaluator.evaluate(
            stage, tag, entries[tag], pair, archive[tag] if archive is not None else None)
        for arm, row in stats.items():
            if pair[arm]["timing"]["watchdog"] == "memory":
                # Preserve independently replayed certificates already saved before the cap.
                row.update(evaluable=True, status="MEMORY_CAP_WITH_SAVED_POOL")
        inputs_by_case[tag] = stats, pools
    picks = prefix + "_DECISIONS.json"
    if not (OUT / picks).exists():
        launcher.checkpoint(Path(picks).stem, status="SEALED", cases=decisions, files=files)
        publish_files([], f"Seal {stage} 30-card Noita hybrid C1 decisions", picks)
    else:
        published(OUT / picks)
        assert read(OUT / picks)["cases"] == decisions and read(OUT / picks)["files"] == files
    if reveal and len(seals) != len(plants) + 1:
        return dict(status="INCOMPLETE", cases={}, completed=list(seals), answer_seal_retained=True)
    answers = reveal() if reveal else {tag: launcher.answer(entries[tag]["answer"]) for tag in plants if tag in seals}
    rows = {tag: evaluator.grade(*inputs_by_case[tag], decisions[tag], answers.get(tag)) for tag in seals}
    primary = evaluator.summary(rows, plants, shuffle, "primary")
    result = dict(status=primary["status"], primary=primary, cases=rows)
    if archive is not None:
        old = read(launcher.PRIOR / "STAGE2.json")["cases"]
        for tag, row in rows.items():
            def choice(view):
                return view["C1"]["text_sha256"] if view["C1"] else None

            assert choice(old[tag]) == choice(row["prior_replay"]), tag
        result["secondary"] = evaluator.summary(rows, plants, shuffle, "secondary")
    return result


def dev():
    published(OUT / "STAGE0.json")
    arms = read(OUT / "STAGE0.json")["admitted_arms"]
    assert arms, "Development requires an admitted arm"
    spec = original_freeze()
    data = inputs()
    if not (OUT / "DEV_START.json").exists():
        launcher.at_stage("DEV", arms=arms, case_order=spec["dev_order"],
                          seconds_per_child=spec["search_seconds"], texts_per_child=spec["texts_per_arm"],
                          inherited_rule=spec["rule"], stage0=pin(OUT / "STAGE0.json"))
    seals = solve_panel("dev", data["cases"], spec["dev_order"], arms, spec["search_seconds"])
    compare = (launcher.remaining() >= SECONDARY_RESERVE
               if not (OUT / "DEV_DECISIONS.json").exists()
               else "secondary" in next(iter(read(OUT / "DEV_DECISIONS.json")["cases"].values()), {}))
    result = grade_panel("dev", data["cases"], seals, launcher.PLANTS, launcher.SHUFFLE,
                         archive=data["archives"] if compare else None)
    return launcher.checkpoint("STAGE1", secondary_run=compare, **result)


if __name__ == "__main__":
    setup()
    dev()
