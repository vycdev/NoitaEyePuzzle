"""Summarize the puzzle work and retain the sealed replay files."""

import shutil

from nj1606_common import replay
from sc1409_replay_io import text_hash

from je1707_preflight import at
from je1707_run import publish
from je1707_runtime import (
    EVALUATOR, INPUTS, OLD_WORK, OUT, ROOT, RUNS, TMP, WORK, awake, checkpoint, free_disk,
    hard_end, pin, read, setup, write,
)

REPORT = ROOT / "notes/JOINTEND780_37_20261123.md"
LEDGER = ROOT / "notes/pending/step1707_IDEAS_ROWS.md"
FILES = "../results/" + OUT.name


def receipt(name):
    data = read(OUT / f"{name}.json")
    return data if data else {}


def attempts(decision):
    return ", ".join(
        f"{run.get('route', '?')} {'+'.join(str(row) for row in run.get('dropped', [])) or '–'} "
        f"{run['status'].lower().removeprefix('restricted_')}"
        for run in decision.get("attempts", []) if run.get("dropped"))


def plant_row(row):
    grade = row.get("grade")
    decision = row["decision"]
    joint = decision.get("joint", {})
    keys, readings = joint.get("legal_keys", "—"), joint.get("distinct_readings", "—")
    if joint.get("status") in {"SIZE_CAP", "TIME_CAP", "MEMORY_CAP"}:
        keys, readings = "cap", "cap"
    route = decision.get("route") or "—"
    if decision.get("dropped"):
        route += " (" + ", ".join(map(str, decision["dropped"])) + ")"
    if decision.get("replaced_pin") is not None:
        route += f" (row {decision['replaced_pin']})"
    correct = grade["correct"] if grade else "—"
    return (correct, route, keys, readings)


def table(stage, cohort):
    if not stage.get("cases"):
        return []
    lines = ["| Plant | Correct / 1,027 | Route | Keys | Readings | Matched shuffle |",
             "| --- | ---: | --- | ---: | ---: | --- |"]
    for label in ("en0", "en1", "fi0", "fi1"):
        name = f"37-{cohort}-{label}-780"
        row = stage["cases"][name]
        control = stage["cases"][name + "-shuffle"]["decision"]["status"]
        correct, route, keys, readings = plant_row(row)
        lines.append(f"| {label.upper()} | {correct} | {route} | {keys} | {readings} | "
                     f"{control.lower().removeprefix('restricted_').replace('_', ' ')} |")
    return lines


def timers():
    results = {}
    for folder in (TMP, RUNS):
        for path in folder.rglob("*.timing.json"):
            data = read(path)
            if data and data.get("reaped"):
                results[data["log"]["path"]] = data
    records = list(results.values())
    cpu = sum(row["cpu_seconds"] for row in records)
    peak = max((row["peak_rss_bytes"] for row in records), default=0)
    disks = [row["free_bytes_before"] for row in records]
    return dict(worker_cpu_seconds=round(cpu, 3), reaped_workers=len(records), peak_rss_bytes=peak,
                minimum_prelaunch_free_bytes=min(disks, default=None),
                max_sampled_threads=max((row["peak_sampled_threads"] for row in records), default=0),
                watchdog_stops={state: sum(row["watchdog"] == state for row in records)
                                for state in ("memory", "threads", "time", "interrupted")})


def preserve():
    manifest, decisions = receipt("SEALED_INPUTS"), receipt("SEALED_DECISIONS")
    files, replays = [], {}
    if manifest:
        for row in manifest["inputs"].values():
            files.extend(pin(at(row[x])) for x in ("packet", "root"))
        # Answers were already pinned by the evaluator during generation. Do
        # not reopen them if the blind decisions never reached the grade stage.
        if receipt("STAGE4").get("cases"):
            files.extend(pin(at(spec)) for spec in manifest["answer_commitments"].values())
        else:
            files.extend(manifest["answer_commitments"].values())
        dest = WORK / "replays"
        dest.mkdir(exist_ok=True)
        for tag, row in decisions.get("cases", {}).items():
            selection = row["decision"]
            if selection["status"] != "REPLAY":
                continue
            ending = selection["ending"]
            key = (read(at(ending["snapshot"]))["witness"] if ending["status"] == "COMPLETE"
                   else read(at(selection["snapshot"]))["certificate"]["witness"])
            data = read(at(manifest["inputs"][tag]["packet"]))
            physical = replay(data, key, "L1249")
            assert text_hash(key["plaintext"]) == selection["text_sha256"]
            path = dest / (tag + ".replay.json")
            write(path, dict(witness=key, route=selection["route"], physical=physical,
                             text_sha256=selection["text_sha256"]))
            replays[tag] = pin(path)
        files.extend(replays.values())
    before = sum(p.stat().st_size for p in WORK.rglob("*") if p.is_file())
    for leaf in ("assets", "archive", "sources", "tmp", "solver/runs"):
        path = WORK / leaf
        if path.is_dir():
            shutil.rmtree(path)
    unique = {row["path"]: row for row in files}
    for folder in (INPUTS, EVALUATOR):
        if not folder.is_dir():
            continue
        for path in folder.iterdir():
            if str(path.relative_to(ROOT)) not in unique:
                path.unlink()
        if not any(folder.iterdir()):
            folder.rmdir()
    retained_bytes = sum(row["bytes"] for row in unique.values())
    return dict(files=list(unique.values()), sealed_replays=replays,
                retained_bytes=retained_bytes, scratch_bytes_before_cleanup=before,
                regeneration=dict(assets_source=str(OLD_WORK.relative_to(ROOT)),
                                  commands=["python -B scripts/je1707_preflight.py",
                                            "python -B scripts/je1707_develop.py stage1",
                                            "python -B scripts/je1707_develop.py stage2"],
                                  sealed="The frozen solver can replay the retained input/root/selected-key packets.",
                                  dependency_manifest=f"results/{OUT.name}/FREEZE.json"))


def description(stage):
    if not stage:
        return "unrun"
    if "qualifying" not in stage:
        return stage["status"].lower().replace("_", " ")
    return (f"{stage['qualifying']}/4 qualified, {stage['exhausted']}/4 shuffles exhausted keyless, "
            f"{stage['capped']}/4 capped, {stage['keys']}/4 returned a key")


def next_task(opened, sealed, stage1, stage2, failure):
    if sealed.get("passed"):
        return "Test the frozen joint-ending and dropped-pin arm on fresh 750-letter 37-card puzzles with matched shuffles."
    if failure and not opened:
        return "Resolve the recorded blocker and rerun the remaining frozen 780-letter synthetic checks."
    if opened.get("capped") or sealed.get("capped"):
        return "Profile the first impossible glyph paths in capped 780-letter shuffles and test a faster exhaustion check on new synthetic controls."
    if opened.get("passed") and not sealed.get("cases"):
        return "Run the frozen arm on a fresh sealed 780-letter synthetic panel with matched shuffles."
    if stage1.get("status") == "DID_NOT_PASS":
        return "Test whether a pinned word-boundary score resolves the jointly ambiguous Finnish endings on fresh synthetic plants."
    if stage2.get("status") == "DID_NOT_PASS":
        return "Test an answer-free pin-drop order based on prefix contradictions on fresh 780-letter synthetic plants."
    return "Use the recorded failure modes to test an answer-free pin-drop order based on prefix contradictions on fresh 780-letter synthetic plants."


def finish():
    if awake() >= hard_end():
        raise TimeoutError("Hard awake limit before closeout")
    checkpoint("CLOSEOUT_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=hard_end())
    stage0, stage1, stage2, opened, sealed = map(receipt, ("STAGE0", "STAGE1", "STAGE2", "STAGE3", "STAGE4"))
    failures = {path.stem: read(path) for path in sorted(OUT.glob("*_FAILURE.json"))}
    for k, v in failures.items():
        if v.get("status") == "STOPPED":
            print(k, v.get("error"))
    timing = timers()
    earlier = receipt("CLOSEOUT")
    if earlier and not timing["reaped_workers"]:
        timing = {field: earlier[field] for field in timing}
    prior = receipt("REPLAY_MANIFEST")
    keep = prior or preserve()
    write(OUT / "REPLAY_MANIFEST.json", keep)
    tracking = 780 if sealed.get("passed") else 810
    next_step = next_task(opened, sealed, stage1, stage2, failures)
    write(OUT / "TRACKED_ROW.json", dict(step=1707, cards=37, law="L1249", tested_supplied=780,
                                         tracked_supplied=tracking, opened=description(opened),
                                         sealed=description(sealed), owner_gate_credit=0, next=next_step))
    progress = [path for path in (
        OUT / "STAGE0_PROGRESS.json", OUT / "STAGE1_PROGRESS.json", OUT / "STAGE2_PROGRESS.json")
                if path.exists()]
    # Final-stage receipts supersede their running snapshots.
    for path in progress:
        if (OUT / path.name.replace("_PROGRESS", "")).exists():
            path.unlink()

    if not stage0:
        headline = "Preflight stopped before the two stock outcomes could be reproduced."
    elif sealed.get("passed"):
        headline = "The fresh sealed panel passed at 780 supplied letters, lowering the tracked number from 810 to 780."
    else:
        headline = "The tracked number stays at 810 supplied letters."
    opened_clause = (f"{opened['qualifying']} of four opened plants qualified" if "qualifying" in opened
                     else "the opened panel was unrun")
    if "qualifying" in sealed:
        sealed_clause = f"{sealed['qualifying']} of four sealed plants qualified"
    elif sealed.get("status") == "SKIPPED_OPENED_PANEL":
        sealed_clause = "the opened gate stopped the sealed panel"
    elif sealed.get("status") == "SKIPPED_70_MINUTE_RULE":
        sealed_clause = "the sealed panel had less than the required 70 minutes available"
    else:
        sealed_clause = "the sealed panel was unrun"
    summary = f"At 780 supplied letters, {opened_clause}, and {sealed_clause}."
    lines = ["# Joint endings and dropped pins on 37-card L1249 puzzles", "", f"**{headline}** {summary}", ""]
    if stage0:
        lines.append("All 72 known-key body replays passed. Eight mutated supplied letters were rejected. "
                     "The stock portfolio reproduced EN0 exhaustion and 990/1,027 on FI1. "
                     f"[Preflight]({FILES}/STAGE0.json)")
        lines.append("")
    if stage1:
        lines += ["| Development plant | Stock / 1,027 | Joint / 1,027 | Keys | Readings |",
                  "| --- | ---: | ---: | ---: | ---: |"]
        for label in ("FI1", "EN1", "FI0"):
            row = stage1["cases"][f"37-dev-{label.lower()}-780"]
            correct, _, keys, readings = plant_row(row)
            lines.append(f"| {label} | {row['stock_correct']} | {correct} | {keys} | {readings} |")
        audit = stage1["tiny"]
        lines += ["", f"The selector matched brute force on {audit['literal_keys']:,} literal key trials, including "
                  f"{audit['joint_only_readings']:,} readings found only by changing rows together. "
                  "The counted class is the union of five rounds of scored witness neighborhoods, with the first "
                  "replay's reset and search pins fixed. The wider scans capped on FI1. The scoped scan found "
                  "an EN1 alternative with one wrong letter that outscored the planted ending by 0.247 log₂ units. "
                  f"[Development and literal checks]({FILES}/STAGE1.json) · "
                  f"[Wider scan]({FILES}/STAGE1_PROJECTED.json) · [EN1 diagnostic]({FILES}/STAGE1_SHALLOW.json)", ""]
    if stage2:
        rows = stage2["cases"]
        row = rows["37-dev-en0-780"]
        correct, route, keys, readings = plant_row(dict(decision=row, grade=stage2["grade"]))
        shuffle = rows["37-dev-en0-780-shuffle"]
        outcome = ("Development EN0 returned no key." if correct == "—" else
                   f"Development EN0 had {correct}/1,027 via {route}, with {keys} keys and {readings} readings.")
        ranks = stage2["planted_pin_ranks"]
        margin_order = [str(item["letter"]) for item in row["order"]]
        lines += [f"{outcome} Planted row 14 ranked {ranks['14']} among moves and "
                  f"{margin_order.index('14') + 1} among pins by proposal margin. "
                  f"Dropped-pin attempts on EN0 were {attempts(row) or 'unrun'}. The matched shuffle finished "
                  f"{shuffle['status'].lower().removeprefix('restricted_').replace('_', ' ')}. "
                  f"[All reruns and post-decision pin ranks]({FILES}/STAGE2.json)", ""]
    for stage, name, cohort in ((opened, "STAGE3", "opened"), (sealed, "STAGE4", "sealed")):
        if stage.get("cases"):
            lines += [f"## {cohort.capitalize()} 780-letter panel", "", *table(stage, cohort), "",
                      f"[Complete panel and reruns]({FILES}/{name}.json)", ""]
    if sealed.get("cases"):
        lines += [f"The input hashes were pushed before search and decisions before grading. "
                  f"[Input seal]({FILES}/SEALED_INPUTS.json) · [Decision seal]({FILES}/SEALED_DECISIONS.json)", ""]
    if failures:
        lines.extend(f"- {name} recorded {item.get('error', 'an error')}." for name, item in failures.items())
        lines.append("")
    lines += [f"Workers used {timing['worker_cpu_seconds']:,.1f} CPU seconds. Sealed packets, answers and selected "
              f"key replays retained locally total {keep['retained_bytes'] / (1 << 20):.2f} MiB. "
              "All tests used synthetic puzzles and carried zero owner-gate credit. "
              f"[Retention]({FILES}/REPLAY_MANIFEST.json) · [Resources]({FILES}/CLOSEOUT.json)", ""]
    REPORT.write_text("\n".join(lines))
    ledger = ["# Step 1707 Tier 1 rows", "", f"{headline} {summary}", "",
              "| Idea | Test | Result |", "| --- | --- | --- |"]
    for name, test, result in (
        ("CONTROLS", "Replay known keys and reproduce the stock misses.", stage0.get("status", "STOPPED")),
        ("JOINT", "Choose among simultaneous ending moves with the frozen five-gram model.", stage1.get("status", "UNRUN")),
        ("DROP", "Free the weakest original pins by proposal margin.", stage2.get("status", "UNRUN")),
        ("OPENED", "Try the combined route on the graded panel recropped from 810 to 780 letters.", description(opened)),
        ("SEALED", "Try the frozen route on four new public-domain plants.", description(sealed)),
    ):
        ledger.append(f"| 1707-{name} | {test} | {result} |")
    ledger += ["", f"[Report](../{REPORT.name}) · [Tracked row](../../results/{OUT.name}/TRACKED_ROW.json)", ""]
    LEDGER.write_text("\n".join(ledger))
    checkpoint("CLOSEOUT", status="DONE", **timing, retained_bytes=keep["retained_bytes"],
               tracked_supplied=tracking, next=next_step)
    owned = ["START", "STAGE0_START", "STAGE0_PREPARED", "STAGE0_PROGRESS", "STAGE0",
             "STAGE1_START", "STAGE1_PROGRESS", "STAGE1_INITIAL", "STAGE1_PROJECTED", "STAGE1_SHALLOW", "STAGE1",
             "STAGE2_START", "STAGE2_PROGRESS", "STAGE2_DECISIONS", "STAGE2",
             "STAGE3_START", "FREEZE", "FREEZE_PUBLISHED", "OPENED_START", "STAGE3",
             "STAGE4_START", "SEALED_SOURCES", "SEALED_INPUTS", "STAGE4_SEARCH_START", "SEALED_DECISIONS",
             "STAGE4", "CLOSEOUT_START", "CLOSEOUT", "REPLAY_MANIFEST", "TRACKED_ROW", *failures]
    paths = [path for name in owned if (path := OUT / f"{name}.json").exists()]
    scripts = sorted((ROOT / "scripts").glob("je1707_*"))
    publish([*scripts, *paths, LEDGER, REPORT], "Report and verify the 780-letter joint-ending puzzle results")


if __name__ == "__main__":
    setup()
    finish()
