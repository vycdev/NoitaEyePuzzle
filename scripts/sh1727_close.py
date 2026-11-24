"""Report the graded panel and retain the local material needed for replay."""

from hashlib import sha256
import json
import shutil

from ft1578_runtime import GIB, ROOT, awake, environment, pin, read
from sh1727_panel import OUT, READING, START, install_clock
import sh1723_run as panel

NOTE = ROOT / "notes/SEALEDHIDDEN83C_20261124.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
RECEIPTS = "../results/sealedhidden83_1723_20261124"


def path_specs(value):
    if isinstance(value, dict):
        if "path" in value and "sha256" in value:
            yield ROOT / value["path"]
        for item in value.values():
            yield from path_specs(item)
    elif isinstance(value, list):
        for item in value:
            yield from path_specs(item)


def retain(decisions, diagnoses):
    files = {p for p in panel.WORK.rglob("*") if p.is_file()}
    before = sum(p.stat().st_size for p in files)
    if diagnoses is None:
        return dict(before_bytes=before, retained_bytes=before, removed_files=0, retained_files=len(files),
                    policy="Keep all checkpoints and search scratch for continuation")
    selection = read(OUT / "SELECTIONS.json")
    checkpoints = read(panel.checked(selection["start_checkpoints"]))
    keep = set(path_specs([read(OUT / "SEALED_INPUTS.json"), selection, decisions,
                           read(OUT / "HARD_MEMORY_CORRECTION.json"),
                           *(list(checkpoints[tag].values()) for tag in diagnoses["misses"])]))
    keep.update(panel.SOLVER / f"{tag}.phases.json" for tag in panel.ORDER)
    keep.update(p for p in files if p.name.endswith(".first.json") or not p.is_relative_to(panel.SOLVER))
    remove = {p for p in files - keep if p.is_relative_to(panel.SOLVER)}
    remove.update(p for p in files if p.is_relative_to(panel.WORK / "tmp"))
    for p in sorted(remove):
        p.unlink()
    tmp = panel.WORK / "tmp"
    shutil.rmtree(tmp)
    tmp.mkdir()
    kept = files - remove
    size = sum(p.stat().st_size for p in kept)
    return dict(before_bytes=before, retained_bytes=size, removed_files=len(remove), retained_files=len(kept),
                below_1_gib=size < GIB, retained_miss_tags=sorted(diagnoses["misses"]),
                retained_local_pins=[pin(p) for p in sorted(kept) if not p.is_relative_to(panel.VAULT)],
                policy="Keep all six decisions, selected and reranked proposals, every miss's starts and weights, "
                       "EN0 start summaries, packets, answers, replay keys, phase evidence and pinned assets")


def reading_details(decisions):
    cases = {}
    for tag, decision in decisions.items():
        trials = [trial["timing"] for trial in decision["trials"].values()]
        peaks = [row.get("peak_sampled_lifetime_footprint_bytes", 0) for row in trials]
        footprint_excess = max((row.get("peak_sampled_lifetime_footprint_bytes", 0) -
                                row.get("footprint_limit_bytes", 0) for row in trials), default=0)
        seconds = decision["cpu_seconds"]
        cases[tag] = dict(status=decision["status"], cpu_seconds=seconds,
                          timer_overrun_seconds=round(max(0., seconds - 1500), 6),
                          peak_sampled_lifetime_footprint_bytes=max(peaks, default=0) or None,
                          max_sampled_footprint_excess_bytes=max(0, footprint_excess),
                          peak_rss_bytes=max(row["peak_rss_bytes"] for row in trials),
                          decision_commit=panel.published(OUT / f"DECISION_{tag}.json"),
                          replay=decision["replay"])
    return cases


def grade_text(grade, readouts):
    if grade is None:
        return f"Grading is pending. {len(readouts)}/6 decisions were pushed."
    verdict = "passed" if grade["status"] == "PASS" else "did not pass"
    plant_count = grade["qualified"]
    silent = sum(row["silent"] for row in grade["shuffles"].values())
    return f"The panel {verdict}. {plant_count}/4 practice texts qualified and {silent}/2 shuffles stayed silent."


def next_task(grade, readouts, diagnoses, audit):
    if grade is None:
        if read(OUT / "S2_STAGE0.json")["status"] == "FAILED":
            return "Resolve the recorded precheck failure before continuing the sealed panel."
        pending = [tag.upper() for tag in panel.ORDER if tag not in readouts]
        if not pending:
            return "Grade the six pushed decisions, then diagnose all misses from the stored proposals."
        return f"Resume the same sealed panel in lane 1 with {', '.join(pending)} and grade after all six decisions are pushed."
    if diagnoses is None or audit is None or audit["status"] != "EXPECTED_MATCH":
        return "Finish the stored-file diagnosis and verify the packet and decision links."
    if "en0" in diagnoses["misses"] and diagnoses["misses"]["en0"]["max_supplied_hits"] < 900:
        return "Use the retained EN0 proposals to test an initialization that can recover the reset names and move rows together."
    if diagnoses["misses"]:
        return "Use the retained missed practice cases to test whether broader row candidates recover the hidden endings."
    return "Repeat the frozen 83-card practice test on a fresh sealed 960-letter panel."


def table_notes(readouts, grade, diagnoses, audit, starts, storage, next_line):
    lines = ["# Sealed 83-card hidden-letter panel, session 2", "", grade_text(grade, readouts), ""]
    precheck = read(OUT / "S2_STAGE0.json")
    if precheck["status"] == "PASS":
        lines.extend([f"The session started at {read(START)['start_utc']} with {precheck['free_disk_bytes']/GIB:.1f} GiB free. "
                      "All six packet pairs, the freeze and the stored selections matched their pushed hashes. "
                      "The four answers were locked at precheck. The 64 MiB probe was killed, the 256 MiB probe completed, "
                      "and FI0 reproduced all nine messages exactly. "
                      f"[Precheck]({RECEIPTS}/S2_STAGE0.json)", ""])
    else:
        lines.extend([f"The precheck stopped the continuation. See the recorded failure. [Precheck]({RECEIPTS}/S2_STAGE0.json)", ""])
    if any(tag in readouts for tag in READING):
        lines += ["| Session 2 case | Decision | CPU s | Overrun s | Peak footprint GiB | Decision commit |",
                  "| --- | --- | ---: | ---: | ---: | --- |"]
        for tag in READING:
            if tag not in readouts:
                continue
            row = readouts[tag]
            peak = row["peak_sampled_lifetime_footprint_bytes"]
            peak_cell = f"{peak/GIB:.3f}" if peak is not None else "unavailable"
            lines.append(f"| {tag.upper()} | {row['status']} | {row['cpu_seconds']:.6f} | "
                         f"{row['timer_overrun_seconds']:.6f} | {peak_cell} | `{row['decision_commit'][:9]}` |")
        lines.extend(["", "The frozen order was exact repair, one v2 pass, exact repair again, then ranked search. "
                      "As in session 1, a legal replay ended the case early. Peak footprint is the largest sampled "
                      "kernel lifetime value for an owned worker. The fatal spawn limits were 5 GiB and 4.5 GiB for ranked search. "
                      f"[Reading receipts]({RECEIPTS}/S2_READOUT.json)", ""])
        if any(readouts[tag]["max_sampled_footprint_excess_bytes"] for tag in READING if tag in readouts):
            for tag in READING:
                excess = readouts.get(tag, {}).get("max_sampled_footprint_excess_bytes", 0)
                if excess:
                    lines.append(f"{tag.upper()} showed a sampled lifetime peak {excess:,} bytes above its configured threshold. "
                                 f"Its separately measured resident-memory peak was {readouts[tag]['peak_rss_bytes']/GIB:.2f} GiB.")
            lines.append("")
    if grade:
        plants = []
        for tag in ("en0", "en1", "fi0", "fi1"):
            result = grade["plants"][tag]["grade"]
            plants.append(f"{tag.upper()} {result['correct']:,}/1,027" if result else f"{tag.upper()} no reading")
        shuffles = [f"{tag.upper()} {row['status']}" for tag, row in grade["shuffles"].items()]
        lines.extend([", ".join(plants) + ". " + ", ".join(shuffles) + ". Every returned plant key replayed all nine messages, "
                      "and any residual letters were certified by the same exact ciphertext replay. "
                      f"[Grade and six decision seals]({RECEIPTS}/S2_GRADES.json)", ""])
    if diagnoses and diagnoses["misses"]:
        lines.extend(["Each miss was compared with the planted key after grading. The component replays below keep the other "
                      "part of the selected key fixed. Counts cover nonfixed rows used anywhere before a message's final emission.", "",
                      "| Miss | Wrong rows | Wrong reset names | Planted rows absent | 960-letter hits with planted rows / names / names plus stored planted rows |",
                      "| --- | ---: | ---: | ---: | --- |"])
        for tag, row in sorted(diagnoses["misses"].items()):
            pick = row["selected"]
            components = [pick[k]["supplied_hits"] for k in
                          ("planted_rows", "planted_names", "planted_names_and_stored_rows")]
            lines.append(f"| {tag.upper()} | {len(pick['wrong_used_rows'])}/{row['used_full']} | "
                         f"{len(pick['wrong_reset_slots'])}/83 | {len(pick['absent_rows'])}/{row['used_full']} | "
                         + " / ".join(map(str, components)) + " |")
        lines.append("")
        for tag, row in sorted(diagnoses["misses"].items()):
            mode = row["selected"]["coordinate_mode"]
            joint = len(row["exact_joint_mode_starts"])
            lines.append(f"{tag.upper()} reached {row['max_supplied_hits']}/960 at best. Across all 16 starts, the lowest "
                         f"error counts were {row['min_wrong_used_rows']} move rows and {row['min_wrong_reset_names']} reset names. "
                         f"{joint}/16 starts recovered both components exactly. The selected reset relabeling moved "
                         f"{len(mode['reader_slots_moved'])}/27 reader seats and disagreed with "
                         f"{len(mode['nonconjugate_used_rows'])}/{mode['exercised_rows']} conjugated move rows.")
            if row["reranked"]:
                reranked = row["reranked"]
                lines.append(f"Reranking raised the match to {reranked['supplied_hits']}/960, with "
                             f"{len(reranked['wrong_used_rows'])}/{row['used_full']} wrong move rows and "
                             f"{len(reranked['absent_rows'])}/{row['used_full']} planted rows still absent.")
        lines.extend([f"[Miss diagnostics and reranked proposals]({RECEIPTS}/S2_STAGE2.json)", ""])
    if starts:
        entries = [f"{row['index']}={row['supplied_hits']}/{len(row['wrong_used_rows'])}/{len(row['wrong_reset_slots'])}"
                   for row in starts["rows"]]
        lines.extend(["EN0 starts, in supplied hits / wrong used rows / wrong reset names order.", "", ", ".join(entries) + ". "
                      f"[All EN0 start records]({RECEIPTS}/S2_EN0_STARTS.json)", ""])
    if audit and audit["status"] == "EXPECTED_MATCH":
        same = sum(row["same_proposal"] for row in audit["findings"])
        differs = [row for row in audit["findings"] if row.get("different_proposal_stats")]
        lines.extend([f"EN-shuffle was made from EN0 and changed {audit['hidden_cells_changed']} hidden ciphertext cells. "
                      f"Both cases gave the proposer the same 960 supplied positions and root domains. {same}/16 paired "
                      "proposals matched apart from runtime. Start 13 and 318/960 therefore match as expected. "
                      f"Each decision pointed to its own full packet. [Audit]({RECEIPTS}/S2_STAGE3.json)", ""])
        if differs:
            differing = differs[0]
            steps = "/".join(str(stats["iterations"]) for stats in differing["different_proposal_stats"])
            lines.extend([f"Start {differing['index']} differed after {steps} EN0/EN-shuffle iterations under the archived "
                          "120-second wall cap. Both proposals scored the same supplied hits.", ""])
    elif audit:
        mismatches = ", ".join(tag.upper() for tag in audit.get("decision_mismatches", []))
        outcome = f"The bookkeeping error affected {mismatches}." if mismatches else "The pairing could not be verified."
        lines.extend([f"{outcome} The frozen grade was recorded before this finding. "
                      f"[Audit failure]({RECEIPTS}/S2_STAGE3.json)", ""])
    retained = ("The six decisions, selected and reranked proposals, all EN0 starts and summaries, packets, answers, "
                "replay keys, phase evidence and pinned assets are available for replay and follow-up."
                if storage["removed_files"] else "All checkpoints and search scratch were retained.")
    lines.extend([f"Kept {storage['retained_bytes']/(1<<20):.1f} MiB. {retained} The test used synthetic data only. "
                  f"[Closeout]({RECEIPTS}/S2_CLOSEOUT.json)", "", f"NEXT: {next_line}", ""])
    NOTE.write_text("\n".join(lines))


def ledger_and_map(grade, readouts, diagnoses, audit, next_line):
    verdict = grade_text(grade, readouts)
    result_sentence = ("We published all six decisions before opening the four answers." if grade else
                       "The four answers stayed locked while the remaining cases waited.")
    recovered = ([tag.upper() for tag, row in grade["plants"].items() if row["qualifies"]] if grade else [])
    joined = ", ".join(recovered)
    if len(recovered) > 1:
        joined = ", ".join(recovered[:-1]) + " and " + recovered[-1]
    reading_sentence = (f"{joined} yielded qualifying practice readings." if recovered else
                        "The session recorded the published replay outcomes for the finished cases.")
    last = ("The English shuffle and its source practice puzzle shared the same supplied letters, which explains the tie."
            if audit and audit["status"] == "EXPECTED_MATCH" else
            "The remaining checkpoint files were kept for the next step.")
    count_words = ("Zero", "One", "Two", "Three", "Four")
    daily_verdict = (f"{count_words[grade['qualified']]} of the four practice puzzles met the accuracy rule." if grade else
                     "The practice panel is still waiting for a grade.")
    summary = ["## Daily summary — November 24, 2026 UTC, step 1727 (session 2)", "",
               "We continued an eighty-three-card practice test that hid sixty-seven letters in each set of messages.",
               result_sentence, reading_sentence, daily_verdict, last, ""]
    rows = ["## Step 1727 · SEALEDHIDDEN83C", "", "| Tier 1 ID | Test | Result |", "| --- | --- | --- |",
            f"| 1727-SEALED960 | Complete the original six-case panel and grade the frozen readings. | {verdict} |"]
    if diagnoses is not None:
        rows.append(f"| 1727-MISS-ORACLE | Compare each miss with its planted names, move rows and stored candidates. | "
                    f"Diagnosed every miss ({len(diagnoses['misses'])} total) and counted all sixteen EN0 starts. |")
    if audit is not None:
        audit_summary = ("The matched shuffle shares the same supplied prefix and start."
                         if audit["status"] == "EXPECTED_MATCH" else "The stored-file audit found a discrepancy.")
        rows.append(f"| 1727-SHUFFLE-AUDIT | Trace the identical English start index and supplied-hit count. | {audit_summary} |")
    rows.extend(["", "[Report](SEALEDHIDDEN83C_20261124.md)", "", ""])
    ledger = LEDGER.read_text()
    marker_end = "[Report](SEALEDHIDDEN83C_20261124.md)\n\n"
    if ledger.startswith(summary[0] + "\n"):
        _, sep, rest = ledger.partition(marker_end)
        assert sep
        ledger = rest
    pending = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        content = path.read_bytes()
        identity = f"{path.relative_to(ROOT)} {sha256(content).hexdigest()}"
        if identity not in ledger:
            ledger += f"\n\n<!-- FOLDED1727 {identity} -->\n{content.decode().rstrip()}\n"
        pending.append(path)
    LEDGER.write_text("\n".join(summary + rows) + ledger)
    for path in pending:
        path.unlink()
    data = json.loads(MAP.read_text())
    identifier = "sh1727-sealed83-hidden960"
    data["nodes"] = [node for node in data["nodes"] if node["id"] != identifier]
    observed = verdict
    if grade:
        figures = [f"{tag.upper()} {row['grade']['correct']:,}/1,027" if row["grade"] else f"{tag.upper()} returned no key"
                   for tag, row in grade["plants"].items()]
        observed += " " + ", ".join(figures) + "."
    data["nodes"].append(dict(id=identifier, parent="fg1412-sealed-seven-sixteenths", kind="test", status="calibration",
                              title="Sealed 83-card practice panel with 960 supplied letters",
                              entryCondition="Four synthetic L1249 plants and two matched shuffles, with 67 hidden letters per case.",
                              rule="Require three of four plants at 98 percent accuracy with exact legal replay, and both shuffles silent.",
                              observed=observed, description="Continuation of the frozen step 1723 decisions with 1,500 CPU seconds per case.",
                              limits="Synthetic practice data with known prefixes and fixed reader sites. A cap does not rule out the model.",
                              next=next_line, evidence=[dict(label="Step 1727 report", path=str(NOTE.relative_to(ROOT)))]))
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return [str(path.relative_to(ROOT)) for path in pending]


def main():
    environment(panel.WORK / "tmp")
    install_clock()
    assert awake() < panel.deadline(2)
    panel.checkpoint("CLOSEOUT_START", 2, status="RUNNING")
    decisions = {tag: read(OUT / f"DECISION_{tag}.json") for tag in panel.ORDER if (OUT / f"DECISION_{tag}.json").exists()}
    readouts = reading_details(decisions)
    grade = read(OUT / "S2_GRADES.json")
    diagnoses = read(OUT / "S2_STAGE2.json")
    audit = read(OUT / "S2_STAGE3.json")
    starts = read(OUT / "S2_EN0_STARTS.json")
    next_line = next_task(grade, readouts, diagnoses, audit)
    storage = retain(decisions, diagnoses if grade is not None and audit and audit["status"] == "EXPECTED_MATCH" else None)
    panel.checkpoint("READOUT", 2, status="COMPLETE" if len(decisions) == 6 else "SESSION_3_NEEDED", cases=readouts)
    table_notes(readouts, grade, diagnoses, audit, starts, storage, next_line)
    folded = ledger_and_map(grade, readouts, diagnoses, audit, next_line)
    panel.checkpoint("CLOSEOUT", 2, status="GRADED" if grade is not None else "SEALED", storage=storage,
                     next_task=next_line, grades_pinned=pin(OUT / "S2_GRADES.json") if grade else None,
                     four_answers_opened=grade is not None, decisions_pushed=list(decisions), pending_rows_folded=folded,
                     exact_awake_seconds=round(awake() - read(START)["start_awake"], 3))


if __name__ == "__main__":
    main()
