"""Summarize the sealed outcomes and retain the puzzle replay materials."""

from collections import Counter

from pf1703_runtime import (ARCHIVE, ASSETS, EVALUATOR, INPUTS, LABELS, OUT, ROOT, RUNS, TMP, WORK,
                           awake, checkpoint, hard_end, pin, read, setup, verify, write)
from pf1703_run import ARMS, publish
from pf1703_search import ARM_CAP, FALLBACK_CAP, PROPOSAL_CAP

NOTE = ROOT / "notes/PINFALLBACK780_37_20261123.md"
LEDGER = ROOT / "notes/pending/step1703_IDEAS_ROWS.md"
GIB = 1 << 30
RESULTS = "../results/" + OUT.name


def panel(name):
    return read(OUT / f"{name}.json") or {}


def summarize(stage):
    return {key: stage[key] for key in ("status", "supplied", "qualifying_plants", "shuffles")
            if key in stage}


def tracked():
    opened = {str(level): summarize(stage) for level in (780, 810) if (stage := panel(f"OPENED{level}"))}
    sealed = panel("STAGE3") or panel("STAGE3_FAILURE")
    passed = sealed.get("status") == "PASS"
    return dict(date="2026-11-23", step=1703, cards=37, family="L1249", alphabet=27,
                messages=9, total_letters=1027, tested_supplied=[int(level) for level in opened],
                opened=opened, selected_opened_supplied=panel("STAGE2").get("selected_level"),
                sealed=summarize(sealed),
                proposed_tracked_supplied=sealed["supplied"] if passed else 840,
                tracked_evidence="Step 1703 fresh sealed panel" if passed else "Step 1698 fresh sealed panel",
                tracked_arm="P8F" if passed else "P8", new_arm="P8F",
                budget=dict(hard_awake_seconds=12600, proposal_seconds=PROPOSAL_CAP,
                            p8_seconds=ARM_CAP, fallback_runs=8, seconds_per_fallback=FALLBACK_CAP,
                            worker_count=1),
                owner_gate_credit=0, actual_input_runs=0)


def retain():
    paths = sorted(path for path in WORK.rglob("*") if path.is_file())
    initial = kept_bytes = sum(path.stat().st_size for path in paths)
    scratch = [path for path in paths if
               (path.is_relative_to(TMP) and
                (".export.json" in path.name or path.name.endswith((".prefix.txt", ".readings.txt"))))
               or (path.is_relative_to(WORK / "sources/catalogue") and
                   path.name.endswith((".zip", ".partial")))]
    removed = []
    for path in sorted(scratch, key=lambda item: item.stat().st_size, reverse=True):
        if kept_bytes <= GIB:
            break
        receipt = pin(path)
        removed.append(receipt)
        kept_bytes -= receipt["bytes"]

    commitments = {}
    for stage in panel("STAGE0").get("panels", {}).values():
        commitments.update(stage["answers"])
    sealed = panel("SEALED_INPUTS").get("answer_commitments", {})
    graded = bool(panel("STAGE3").get("cases"))
    commitments.update(sealed)
    closed = {} if graded else {ROOT / spec["path"]: spec for spec in sealed.values()}
    for spec in commitments.values():
        path = ROOT / spec["path"]
        assert path.is_relative_to(EVALUATOR) and path.stat().st_size == spec["bytes"]
        if path not in closed:
            verify(spec)

    removed_paths = {ROOT / spec["path"] for spec in removed}
    keep = [path for path in paths if path not in removed_paths]
    directories = (ARCHIVE, ASSETS, EVALUATOR, INPUTS, RUNS, WORK / "sources")
    replay_files = [closed[path] if path in closed else pin(path) for path in keep
                    if (any(path.is_relative_to(directory) for directory in directories) or
                        path.name.endswith(".readings.txt") or path.name.startswith("farthest-"))
                    and not path.name.endswith((".log", ".timing.json"))]
    manifest = dict(files=replay_files, removed=removed, answer_commitments=commitments,
                    seeds_and_cuts="STAGE0.json, FREEZE.json and SEALED_INPUTS.json when present",
                    dependencies="FREEZE.json and the previous step's verified assets",
                    python="/Users/vycdev/eyeloop/venv/bin/python", invocation_order=[
                        "python -B scripts/pf1703_preflight.py",
                        "python -B scripts/pf1703_develop.py",
                        "python -B scripts/pf1703_run.py freeze",
                        "python -B scripts/pf1703_run.py stage2",
                        "python -B scripts/pf1703_run.py stage3",
                        "python -B scripts/pf1703_close.py"],
                    verifier="scripts/nj1606_common.py replay(packet, witness, 'L1249')",
                    witness_location="Arm snapshot certificate.witness or complete ending snapshot witness")
    write(OUT / "REPLAY_MANIFEST.json", manifest)
    for path in sorted(removed_paths):
        path.unlink()
    return dict(initial_bulk_bytes=initial, retained_bytes=kept_bytes, removed_bytes=initial-kept_bytes,
                retained_files=len(keep), removed_files=len(removed))


def grade_text(attempt):
    grade = attempt.get("grade")
    if not grade:
        return state_text(attempt)
    count = f'{grade["correct"]:,}'
    return count if grade["correct"] >= 1007 else f"{count} (below 98%)"


def state_text(attempt):
    states = {
        "RESTRICTED_EXHAUSTED": "exhausted", "BASE_ROOT_UNSAT": "exhausted",
        "TIME_CAP": "capped, keyless", "REPLAY": "legal key", "ERROR": "error",
        "NOT_RUN_HARD_LIMIT": "stopped by time limit", "NOT_RUN_PROPOSAL_FAILURE": "proposal incomplete",
    }
    return states.get(attempt.get("status"), "unrun")


def per_panel(level, name, stage):
    output = []
    for label in LABELS:
        tag = f"37-{name}-{label}-{level}"
        case = stage["cases"][tag]
        null = stage["cases"][tag + "-shuffle"]
        p8, p8f = (case["attempts"][arm] for arm in ARMS)
        changed = p8f.get("replaced_pin")
        route = ("stock" if p8f.get("route") == "P8" else "none") if changed is None else (
            f'{p8f["route"].split("-")[-1]} / row {changed}')
        hits = case["proposal"].get("prefix_hits", "—")
        pins = case["proposal"].get("planted", {}).get("pin_ranks")
        ranks = ", ".join(f"{row} · {rank}" for row, rank in sorted(pins.items(), key=lambda item: int(item[0]))) if pins else "—"
        output.append(f'| {label.upper()} | {hits} | {ranks} | {grade_text(p8)} | {grade_text(p8f)} | '
                      f'{route} | {state_text(null["attempts"]["P8"])} | {state_text(null["attempts"]["P8F"])} |')
    return output


def report(row, resources):
    dev = panel("STAGE1") or panel("STAGE1_PROGRESS")
    preflight, joint = panel("STAGE0"), panel("STAGE0_JOINT")
    levels = row["tested_supplied"]
    sealed = panel("STAGE3")
    dev_attempts = dev.get("cases", {}).get("37-sealed-en0-840", {}).get("attempts", {})
    if sealed.get("status") == "PASS":
        level = sealed["supplied"]
        lead = f"**The one-pin fallback read {sealed['qualifying_plants']['P8F']} of four fresh 37-card plants at {level} supplied letters.** All four shuffle portfolios exhausted keyless, supporting a tracked decrease from 840 to {level}."
    elif levels:
        reads = ", ".join(f"{row['opened'][str(level)]['qualifying_plants']['P8F']}/4 at {level}" for level in levels)
        lead = f"**The one-pin fallback read {reads} on the opened panel.** The tracked threshold remains 840 supplied letters."
    else:
        lead = "**The one-pin fallback did not advance to the lower-letter panels.** The tracked threshold remains 840 supplied letters."

    lines = ["# One-pin fallback on 37-card L1249 puzzles", "", lead, ""]
    if dev_attempts:
        p8, p8f = (dev_attempts[arm] for arm in ARMS)
        fallback_result = (f"returned {grade_text(p8f)} of 1,027 using {p8f['route']}"
                           if p8f.get("grade") else f"ended {state_text(p8f)}")
        lines += [f"On step 1698’s EN0 at 840 letters, P8 {state_text(p8)}. P8F {fallback_result}. Row 14 ranked "
                  f"{dev['pin_14_margin_rank']} by proposal score gap. "
                  f"{dev.get('shuffle_keyless', 0)}/5 development shuffles stayed keyless "
                  f"({dev.get('shuffle_capped', 0)} capped). [Development receipt]({RESULTS}/STAGE1.json)", ""]
    if preflight and joint:
        lines += ["The known keys replayed all 72 bodies and rejected eight changed supplied cells. "
                  f"The tiny audit covered {preflight['tiny']['literal_keys']:,} literal keys across six cases. "
                  "The ending distances below are witnessed with the planted reset fixed. "
                  f"[Replay checks]({RESULTS}/STAGE0.json) · [Joint witnesses]({RESULTS}/STAGE0_JOINT.json)", "",
                  "| Supplied | Variable positions | Largest single-row differences | Largest witnessed joint differences |",
                  "| ---: | --- | --- | --- |"]
        for level in (780, 810):
            tags = [f"37-opened-{label}-{level}" for label in LABELS]
            parts = [[preflight["endings"][tag][key] for tag in tags]
                     for key in ("variable_positions", "max_single_reading_differences")]
            parts.append([joint["cases"][tag]["certified_joint_maximum"] for tag in tags])
            lines.append(f"| {level} | " + " | ".join(", ".join(map(str, values)) for values in parts) + " |")
        lines.append("")
    panels = [(level, "opened", panel(f"OPENED{level}")) for level in levels]
    if "cases" in sealed:
        panels.append((sealed["supplied"], "sealed", sealed))
    for level, name, stage in panels:
        result = stage["qualifying_plants"]
        receipt = f"OPENED{level}" if name == "opened" else "STAGE3"
        lines += [f"## {name.title()} panel at {level}", "",
                  f"P8 read {result['P8']}/4 and P8F read {result['P8F']}/4. The panel "
                  f"{'passed' if stage['passed'] else 'did not pass'}. Correct letters are out of 1,027. "
                  f"Pin ranks are row · rank. [Panel receipt]({RESULTS}/{receipt}.json)", "",
                  "| Plant | Proposal agreement | Planted pin ranks | P8 | P8F | P8F route | P8 shuffle | P8F shuffle |",
                  "| --- | ---: | --- | --- | --- | --- | --- | --- |",
                  *per_panel(level, name, stage), ""]
    if sealed.get("status") == "SKIPPED_OPENED_GATE":
        lines += ["The sealed panel stayed closed because neither opened level passed.", ""]
    elif sealed.get("status") == "SKIPPED_80_MINUTE_RULE":
        lines += ["The sealed panel stayed closed because fewer than 80 awake minutes remained.", ""]
    for failure in ("STAGE0_FAILURE", "STAGE1_FAILURE", "FREEZE_FAILURE", "STAGE2_FAILURE", "STAGE3_FAILURE"):
        detail = panel(failure)
        if detail:
            lines += [f"The run stopped at {failure.removesuffix('_FAILURE').lower()}. "
                      f"[Failure receipt]({RESULTS}/{failure}.json)", ""]
    if "cases" in sealed:
        lines += [f"Input hashes were pushed before search, and blind decisions were pushed before grading. "
                  f"[Sources]({RESULTS}/SEALED_SOURCES.json) · [Input hashes]({RESULTS}/SEALED_INPUTS.json) · "
                  f"[Decisions]({RESULTS}/SEALED_DECISIONS.json)", ""]
    lines += [f"The run started at {panel('START')['start_utc']} and reached closeout after "
              f"{resources['awake_seconds']/60:.1f} awake minutes. "
              f"{resources['owned_children']} reaped workers used {resources['child_cpu_seconds']:,.1f} CPU seconds. "
              f"Kept {resources['retained_bytes']/2**20:,.0f} MiB locally, including packets, answers, proposals "
              f"and replay files. All runs used synthetic puzzles and earned zero owner-gate credit. "
              f"[Resources]({RESULTS}/CLOSEOUT.json) · [Replay manifest]({RESULTS}/REPLAY_MANIFEST.json) · "
              f"[Tracked row]({RESULTS}/TRACKED_ROW.json)", ""]
    NOTE.write_text("\n".join(lines))
    if sealed.get("status") == "PASS":
        second = f"The fresh sealed panel passed at {sealed['supplied']} supplied letters."
    elif levels:
        second = "The tracked threshold remains 840 supplied letters."
    else:
        second = "The lower-letter search stayed closed."
    first = (f"On the graded 840-letter English case, the fallback {fallback_result} "
             f"({dev.get('shuffle_keyless', 0)}/5 keyless shuffle controls).") if dev_attempts else (
             "The work reached the synthetic replay and enumeration checks.")
    rows = [
        ("1703-PINFALLBACK-CONTROLS", "Recrop four graded fixtures at 780 and 810 and audit exact replay.",
         f"**{preflight.get('status', 'INCOMPLETE')}.** Joint witness scan {joint.get('status', 'incomplete')}."),
        ("1703-PINFALLBACK-840", "Replace one pin at a time by its second native choice.",
         f"**{dev.get('status', 'INCOMPLETE')}.** {first}"),
    ]
    for level, name, stage in panels:
        result = stage["qualifying_plants"]
        nulls = stage["shuffles"]["P8F"]
        rows.append((f"1703-PINFALLBACK-{name.upper()}{level}", "Compare stock P8 and P8F against matched suffix shuffles.",
                     f"**{stage['status']}, synthetic.** P8 {result['P8']}/4, P8F {result['P8F']}/4, "
                     f"{nulls['exhausted']}/4 exhausted keyless and {nulls['capped']}/4 capped."))
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text("\n".join(["# Step 1703 Tier 1 rows", "", f"{first} {second}", "",
                                 "| Idea | Test | Result |", "| --- | --- | --- |",
                                 *(f"| {idea} | {test} | {result} |" for idea, test, result in rows),
                                 "", f"[Report](../{NOTE.name}) · [Tracked row](../{RESULTS}/TRACKED_ROW.json)", ""]))


def close():
    setup()
    checkpoint("CLOSEOUT_START", status="RUNNING", deadline_awake=hard_end())
    timings = sorted((read(path) for path in WORK.rglob("*.timing.json")), key=lambda row: row["launched_utc"])
    assert all(row["reaped"] for row in timings)
    stats = retain()
    row = tracked()
    write(OUT / "TRACKED_ROW.json", row)
    stats_path = checkpoint(
        "CLOSEOUT", status="COMPLETE" if awake() < hard_end() else "HARD_LIMIT_REACHED",
        owned_children=len(timings), child_cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
        child_awake_seconds=round(sum(row["awake_seconds"] for row in timings), 3),
        max_child_peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
        max_sampled_child_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
        watchdogs=Counter(row["watchdog"] or "none" for row in timings), **stats,
        child_receipts=timings)
    report(row, read(stats_path))
    changes = [NOTE, LEDGER, *sorted(OUT.glob("*.json")), *sorted((ROOT / "scripts").glob("pf1703_*.py"))]
    revision = publish(changes, "Report the 37-card one-pin fallback puzzle results")
    print(f"Pushed closeout at {revision}", flush=True)


if __name__ == "__main__":
    close()
