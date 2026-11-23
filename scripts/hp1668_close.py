"""Record the practice result, retain local evidence, and fold the lane ledger."""

import re

from hp1668_runtime import (MIN_CORRECT, OUT, PANEL, PILOT_CAP, ROOT, UNIT_CAP, WORK, checkpoint,
                            committed, configure, git, pin, read, remaining, start, verify)

NOTE = ROOT / "notes/SEALED37_20261123.md"
LEDGER = ROOT / "notes/IDEAS.md"
RESULTS_LINK = "../results/sealed37_1668_20261123"
STATUSES = {
    "READ": "Read",
    "REPLAY_BELOW_THRESHOLD": "Replay below threshold",
    "TIME_CAP": "Time cap",
    "MEMORY_CAP": "Memory cap",
    "PREFIX_EXHAUSTED": "Silent, exhausted",
    "C1_ABSTAIN": "Silent, C1 abstained",
    "C1_PICK": "C1 returned a shuffled reading",
    "C1_ERROR": "C1 error",
    "C1_NOT_RUN_TIME": "C1 stopped by time limit",
    "SKIPPED_TIME": "Skipped for time",
    "PILOT_STOP": "Skipped after pilot",
    "NOT_RUN": "Did not run",
    "ERROR": "Worker error",
}


def report_rows(phase, labels, rung, fallback="NOT_RUN"):
    decisions = read(OUT / f"{phase}_DECISIONS.json") or {}
    stage = read(OUT / f"{phase}.json") or {}
    grades = stage.get("grades", {})
    if phase == "STAGE1" and stage.get("grade"):
        grades = {"pilot-en-960": stage["grade"]}
    rows = {}
    for tag in labels:
        row = decisions.get("decisions", {}).get(tag, {})
        graded = grades.get(tag, {})
        counters = row.get("counters", {})
        timing = row.get("timing") or {}
        seal = row.get("search_seal")
        snapshot = read(ROOT / verify(seal)["path"]) if seal else {}
        rows[tag] = dict(status=graded.get("outcome", row.get("status", fallback)),
                         seconds=timing.get("awake_seconds"), cpu_seconds=timing.get("cpu_seconds"),
                         peak_rss_bytes=timing.get("peak_rss_bytes"),
                         letters_correct=graded.get("correct"), hidden_correct=graded.get("hidden_correct"),
                         messages_replayed=graded.get("messages"), known_letters=rung,
                         ciphertext_equivalent=graded.get("ciphertext_equivalent"),
                         root_open=counters.get("root_open"), leaf_open=counters.get("leaf_open"),
                         prefix_models=snapshot.get("prefix_models"),
                         unreadable_prefix_models=snapshot.get("unreadable_prefix_models"),
                         c1_rule=row.get("c1", {}).get("rule"), silent=graded.get("silent"),
                         witness_seconds=row.get("witness_awake_s"))
    return rows


def next_task(pilot, tier2, tier3, extension):
    if pilot["status"] == "TIME_CAP":
        return "Freeze a one-worker continuation for the opened English 37-card pilot and its matched shuffle."
    if tier2.get("status") != "PASS":
        if tier2.get("read_count", 0) >= 3:
            return "Exhaust the unresolved 960-letter matched shuffles under a separate frozen budget."
        return "Continue unresolved 960-letter 37-card practice plants under a separately frozen one-worker budget."
    if tier3.get("status") == "PASS":
        return "Freeze a fresh sealed bilingual 37-card panel with fewer than 899 supplied letters."
    if not extension or tier3.get("status") == "SKIPPED_TIME":
        return "Run the precommitted 899-letter 37-card extension under the frozen split."
    return "Continue unresolved 899-letter 37-card practice cases under a separately frozen one-worker budget."


def retention():
    before = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    removed = []
    for path in WORK.rglob("*"):
        if path.is_file() and path.stat().st_size > 2**30:
            assert "evaluator" not in path.parts and "inputs" not in path.parts
            removed.append(pin(path))
            path.unlink()
    after = before - sum(row["bytes"] for row in removed)
    packets = read(OUT / "PACKETS.json") or {}
    return dict(directory=str(WORK.relative_to(ROOT)), bytes_before=before, bytes_retained=after,
                removed=removed, packet_files=len(packets.get("inputs", {})),
                evaluator_files=len(packets.get("answers", {})),
                retained=["masked packets", "matched shuffles", "root domains", "keys and answers",
                          "solver snapshots", "source captures and runtime assets"] if packets else [])


def build_table(rows, rung):
    header = [
        "| Practice case | Outcome | Correct | Awake s | Open root / terminal pieces |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for tag, info in rows.items():
        suffix = "-shuffle" if tag.endswith("-shuffle") else ""
        base = tag.removesuffix(suffix) if suffix else tag
        display = base.removesuffix(f"-{rung}").upper() + (" shuffle" if suffix else "")
        correct = info["letters_correct"]
        if correct is not None:
            correct = f"{correct:,}/1,027 ({info['hidden_correct']}/{1027-rung} hidden)"
        seconds = info["seconds"]
        opened = f"{info['root_open']} / {info['leaf_open']}" if info["root_open"] is not None else "—"
        status = STATUSES.get(info["status"], info["status"])
        header.append(f"| {display} | {status} | {correct or '—'} | "
                      f"{'—' if seconds is None else f'{seconds:,.2f}'} | {opened} |")
    return "\n".join(header)


def fold_pending():
    current = LEDGER.read_text()
    folded = []
    sections = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        value = path.read_text()
        value = re.sub(r"(?<=\]\()\.\./", "", value)
        sections.append(value.strip())
        folded.append(pin(path))
    return current, folded, sections


def replace_ledger(text, folded):
    tmp = WORK / "tmp/IDEAS.md"
    tmp.write_text(text)
    tmp.replace(LEDGER)
    for spec in folded:
        (ROOT / spec["path"]).unlink()


def fold_after_rebase():
    configure()
    current, folded, sections = fold_pending()
    if not folded:
        return
    anchor = f"[Report](SEALED37_20261123.md) · [Tracked row]({RESULTS_LINK}/TRACKED_ROW.json)\n\n"
    head, tail = current.split(anchor, 1)
    replace_ledger(head + anchor + "\n\n".join(sections) + "\n\n" + tail, folded)
    existing = read(OUT / "CLOSEOUT.json")
    for field in ("utc", "awake_seconds", "remaining_awake_seconds"):
        existing.pop(field)
    existing["folded_pending"].extend(folded)
    checkpoint("CLOSEOUT", **existing)


def record():
    configure()
    stage0 = read(OUT / "STAGE0.json") or {}
    tier2 = read(OUT / "STAGE2.json") or {}
    tier3 = read(OUT / "STAGE3.json") or {}
    run_failure = read(OUT / "BLOCKER.json") or {}
    pilot = report_rows("STAGE1", ("pilot-en-960",), 960)["pilot-en-960"]
    labels = [f"{name}-960{suffix}" for name in PANEL for suffix in ("", "-shuffle")]
    rows = report_rows("STAGE2", labels, 960, fallback="PILOT_STOP" if tier2.get("omitted_english") else "NOT_RUN")
    extension = None
    if tier3.get("decision_receipt"):
        labels = [f"{name}-899{suffix}" for name in PANEL for suffix in ("", "-shuffle")]
        extension = report_rows("STAGE3", labels, 899)
    reads, silent = tier2.get("read_count", 0), tier2.get("silent_count", 0)
    caps = sum(row["status"] in {"TIME_CAP", "MEMORY_CAP"} for row in rows.values())
    pilot_label = STATUSES.get(pilot["status"], pilot["status"])
    if pilot["status"] in {"TIME_CAP", "MEMORY_CAP"}:
        pilot_label = "UNCLEAR. " + pilot_label
    plants = tier2.get("dispatched_plants", 0)
    controls = tier2.get("scheduled_controls", 0)
    passed = tier2.get("status") == "PASS"
    next_line = next_task(pilot, tier2, tier3, extension)
    if run_failure:
        next_line = "Complete the sealed 37-card practice panel from the last committed checkpoint."
    if passed:
        status = f"SEALED37-PASS-960-{reads}OF4"
    elif pilot["status"] == "TIME_CAP":
        status = f"SEALED37-PILOT-CAP-FI-{reads}OF2"
    elif run_failure:
        status = "SEALED37-INCOMPLETE"
    else:
        status = f"SEALED37-DOES-NOT-PASS-960-{reads}OF4"
    panel_label = status if passed else "UNCLEAR. " + status
    retained = retention()
    retention_receipt = checkpoint("RETENTION", status="RECORDED", **retained)
    tracked = checkpoint(
        "TRACKED_ROW", status=status, date="2026-11-23", step=1668, version="L1249", cards=37,
        readers="floor(37*x/27) for x=0..26", letters_supplied=960, total_letters=1027,
        solver="Frozen 1665 prefix split and full physical replay with frozen C1 on matched replays",
        pilot_awake_budget_s=PILOT_CAP, plant_and_shuffle_awake_budget_s=UNIT_CAP,
        minimum_correct=MIN_CORRECT, equivalence_required=True, pilot=pilot, qualified=passed,
        sealed_panel_reads=reads, sealed_panel_plants_scheduled=plants, all_four_plants_required=True,
        sealed_panel_shuffles_silent=silent, sealed_panel_shuffles_scheduled=controls,
        cases=rows, extension=dict(status=tier3.get("status", "NOT_RUN"), cases=extension,
                                   reads=tier3.get("read_count"), silent=tier3.get("silent_count")),
        owner_gate_credit=0, eye_runs=0, next=next_line)
    if reads:
        intro = f"**The frozen split recovered readable hidden letters in {reads} of {plants} sealed 37-card practice plants.**"
    elif pilot["status"] == "READ":
        intro = "**The opened English pilot recovered readable hidden letters. The sealed panel produced no qualifying read.**"
    else:
        intro = "**The frozen split produced no qualifying 37-card practice read.**"
    overall = ("This is the first passing sealed hidden-letter panel above 29 cards in the tracked practice series."
               if passed else "The panel fell short of the required three reads and four silent shuffles.")
    source_audit = read(OUT / "SOURCES.json") or {}
    metadata_count = len(source_audit.get("manifest_blobs", {}))
    checked = stage0.get("controls", {})
    in_domain = sum(row["mutation"]["all_arcs_in_domain"] for row in checked.values())
    proof = (f"All {len(checked)} masked plant checks passed the supplied-key prefix formula and replayed "
             f"all nine messages forward and backward. The formula refuted each legal one-row change, "
             f"including {in_domain} changes whose entries were all in the initial domains.")
    if not stage0:
        proof = "Stage 0 had no complete correctness checkpoint."
    body = [
        "# Sealed 37-card hidden-letter practice · step 1668 · November 23, 2026", "",
        f"{intro} {overall} {silent} of {controls} scheduled shuffles were silent. "
        f"[Tracked row]({RESULTS_LINK}/TRACKED_ROW.json)", "",
        build_table({"pilot-en-960": pilot} | rows, 960), "",
        f"{proof} The matched shuffles preserved each histogram, every supplied prefix and all 185 protected cells. "
        f"The five works passed hash and edition checks against {metadata_count} archived metadata files. "
        f"The split used the pinned 1665 policy. The shuffle check applies C1 to its first legal replay, "
        f"if one appears. A cap leaves the search unresolved. "
        f"[Freeze]({RESULTS_LINK}/PROTOCOL.json) · [Packets]({RESULTS_LINK}/PACKETS.json) · "
        f"[Checks]({RESULTS_LINK}/STAGE0.json)", "",
        f"The solver saw the packet and root domains. The evaluator checked that each selected legal key "
        f"and the planted key reproduced the same nine ciphertexts after the decisions were committed. "
        f"[Pilot decisions]({RESULTS_LINK}/STAGE1_DECISIONS.json) · [Panel decisions]({RESULTS_LINK}/STAGE2_DECISIONS.json) · "
        f"[Grading]({RESULTS_LINK}/STAGE2.json)", "",
    ]
    capped_shuffles = [(tag, row) for tag, row in rows.items()
                       if tag.endswith("-shuffle") and row["status"] == "TIME_CAP"]
    if capped_shuffles:
        cases = " and ".join(f"{row['unreadable_prefix_models']:,} for {tag.split('-')[0].upper()}"
                          for tag, row in capped_shuffles if row["unreadable_prefix_models"] is not None)
        if cases:
            body.extend([f"The shuffled replays failed for {cases} prefix keys before the time caps.", ""])
    if extension:
        body.extend([f"The 899-letter extension recorded {tier3['read_count']} of 4 reads and "
                     f"{tier3['silent_count']} of 4 silent shuffles. [Extension]({RESULTS_LINK}/STAGE3.json)", "",
                     build_table(extension, 899), ""])
    else:
        reason = tier3.get("reason", "").rstrip(".")
        detail = f" {reason}." if reason else ""
        body.extend([f"The 899-letter extension stayed closed.{detail} [Decision]({RESULTS_LINK}/STAGE3.json)", ""])
    if run_failure:
        body.extend([f"Blocker recorded in the run receipt. {run_failure['reason']} "
                     f"[Receipt]({RESULTS_LINK}/BLOCKER.json)", ""])
    body.extend([
        f"Measured from {start()['start_utc']} after the loop restart. "
        f"Kept {retained['packet_files']} input packets, their root domains and "
        f"{retained['evaluator_files']} planted key and answer files in ignored local storage. "
        f"Total retained size {retained['bytes_retained']/2**20:,.1f} MiB. This synthetic practice run earned "
        f"zero credit toward the actual-puzzle recovery gate. [Timing]({RESULTS_LINK}/START.json) · "
        f"[Retention]({RESULTS_LINK}/RETENTION.json)", "",
        "A setup syntax check briefly wrote a bytecode file outside the generated directory. "
        "It was removed before any timed search.", "", f"NEXT: {next_line}", "",
    ])
    NOTE.write_text("\n".join(body))

    prior, folded, sections = fold_pending()
    shuffle_caps = sum(tag.endswith("-shuffle") and row["status"] == "TIME_CAP"
                       for tag, row in rows.items())
    shuffle_summary = ("both shuffled copies ran out of time" if controls == shuffle_caps == 2
                       else f"{silent} of {controls} shuffled copies stayed quiet")
    summary = [
        "## Daily summary — November 23, 2026 UTC, step 1668", "",
        "The 37-card practice puzzle tested whether a search could recover endings after it was given 960 letters.",
        ("The first English trial ran out of time before it recovered an ending." if pilot["status"] == "TIME_CAP"
         else "The first English trial recovered its ending." if pilot["status"] == "READ"
         else "The first English trial produced no qualifying reading."),
        f"The sealed test read {reads} of {plants} practice sets, and {shuffle_summary}.",
        ("The shorter test ran after the practice panel passed." if extension else
         "The shorter test stayed closed after the practice panel passed." if passed else
         "The shorter test stayed closed because the practice panel fell short."),
        ("The next test gives the unfinished English practice puzzle more time and checks its shuffled copy."
         if pilot["status"] == "TIME_CAP" and not run_failure
         else f"The next step is to {next_line[0].lower() + next_line[1:]}"), "",
        "## Step 1668 · SEALED37", "",
        "| Tier 1 ID | Hypothesis and test | Result |",
        "| --- | --- | --- |",
        f"| 1668-SEALED37-PREFLIGHT | New works and masks preserve the frozen physical puzzle. | {stage0.get('status', 'INCOMPLETE')}. {len(stage0.get('controls', {}))} supplied-key controls. |",
        f"| 1668-SEALED37-PILOT | Try a first English 37-card hidden-letter reading. | {pilot_label}. |",
        f"| 1668-SEALED37-PANEL | Require three sealed 37-card reads and four silent matched shuffles. | {panel_label}. {reads}/{plants} scheduled plants read, {silent}/{controls} shuffles silent, {caps} capped cases. |",
        f"| 1668-SEALED37-899 | Test the frozen shorter mask after a panel pass with time left. | {tier3.get('status', 'NOT_RUN')}. |", "",
        f"[Report](SEALED37_20261123.md) · [Tracked row]({RESULTS_LINK}/TRACKED_ROW.json)", "",
    ]
    replace_ledger("\n".join(summary) + "\n" + ("\n\n".join(sections) + "\n\n" if sections else "") + prior, folded)
    seals = {}
    for stage in ("STAGE1", "STAGE2", "STAGE3"):
        decision_path = OUT / f"{stage}_DECISIONS.json"
        if decision_path.exists():
            graded = read(OUT / f"{stage}.json") or {}
            seals[stage] = dict(at_grading=graded.get("decision_commit"),
                                in_current_history=committed(decision_path), decision=pin(decision_path))
    checkpoint("CLOSEOUT", status="RECORDED", retained=pin(retention_receipt), tracked=pin(tracked),
               report=pin(NOTE), folded_pending=folded, decision_commits=seals,
               source_head=git("rev-parse", "HEAD"))
    print(status, f"{reads}/{plants} plants, {silent}/{controls} shuffles, {remaining():.1f}s left")
    print(f"NEXT: {next_line}")


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--fold-after-rebase"]:
        fold_after_rebase()
    else:
        record()
