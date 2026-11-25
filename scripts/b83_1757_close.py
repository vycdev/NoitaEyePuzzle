"""Summarize finished work and publish the lane-local report and ledger rows."""

from b83_1757_common import OUT, ROOT, SCRIPT, WORK, checkpoint, left, pin, publish, read, setup

REPORT = ROOT / "notes/BLAME83_20261125.md"
LEDGER = ROOT / "notes/pending/step1757_IDEAS_ROWS.md"


def cpu(row):
    return row.get("cpu_seconds", row.get("timing", {}).get("cpu_seconds"))


def grade_text(row):
    score = row.get("grade", {})
    if score.get("correct") is not None:
        return f'{score["correct"]:,}/1,027'
    if row.get("witness"):
        return "Legal key"
    return "No key recovered"


def cases_table(receipts):
    if not receipts:
        return ""
    rows = ["| Case | Free letters | Outcome | CPU seconds |", "| --- | --- | --- | ---: |"]
    for row in receipts:
        freed = ", ".join(map(str, row.get("free", []))) or "None"
        name = row.get("label", row["case"])
        outcome = grade_text(row)
        seconds = cpu(row)
        rows.append(f"| {name} | {freed} | {outcome} ({row['status']}) | "
                    f"{seconds:.3f} |" if seconds is not None else
                    f"| {name} | {freed} | {outcome} ({row['status']}) | — |")
    return "\n".join(rows)


def stage_cases(glob):
    return [read(p) for p in sorted(OUT.glob(glob))]


def oracle_counters(rows):
    if not rows:
        return ""
    metrics = []
    for row in rows:
        arms = row["arms"]
        calls = sum(a.get("solve_calls", 0) for a in arms)
        models = sum(a.get("candidate_keys", 0) for a in arms)
        conflicts = sum(a.get("sat", {}).get("conflicts", 0) for a in arms)
        metrics.append(f"{row['label']} {calls:,}/{models:,}/{conflicts:,}")
    return "Solver calls, candidate keys and conflicts by oracle arm were " + ", ".join(metrics) + "."


def describe_pilot(pilot):
    if pilot is None:
        return "The blame pilot was held at the oracle gate."
    ranks = pilot["true_letter_ranks"]
    descriptions = []
    for tag in ("en1", "fi1", "en0"):
        if tag in ranks:
            names = ", ".join(f"{letter} → {rank}" for letter, rank in sorted(
                ranks[tag].items(), key=lambda pair: int(pair[0])))
            descriptions.append(f"{tag.upper()} {names}")
    summary = "One-based blame ranks for missing letters are listed by case. " + ". ".join(descriptions) + "."
    if pilot["fi1_letter12_rank"] is not None:
        summary += f" FI1 letter 12, which was already in the menu, ranked {pilot['fi1_letter12_rank']}."
    if pilot["missing"]:
        summary += " The awake limit interrupted the pilot before " + ", ".join(pilot["missing"]) + " finished."
    return summary


def next_task(stage1, stage2, stage3, stage4):
    if not stage1 or not stage1["exact_oracle_pass"]:
        return ("Test a glyph-path solver that propagates only the affected sites on the opened 720-letter "
                "Finnish oracle case.")
    if not stage2 or stage2["status"] != "COMPLETE":
        return "Finish the remaining frozen v4w blame-pilot reruns on the opened 720-letter cases."
    top_four_missing = any(rank > 4 for tag in ("en1", "fi1")
                           for rank in stage2["true_letter_ranks"].get(tag, {}).values())
    if not stage3 or stage3["status"] == "AWAKE_LIMIT":
        if top_four_missing:
            return ("Rank pairs of hidden-only potential move rows by exact glyph-path replay on the "
                    "opened 720-letter misses.")
        return "Finish the remaining 720-letter development reruns under the frozen blame rule."
    if stage3["status"] == "SHUFFLE_KEY":
        return "Trace the free move sites used by the certified shuffle key to locate the false positive."
    if stage3["status"] != "PASS":
        return "Test single-use replay attribution that follows shared move sites across all nine opened practice messages."
    if not stage4 or stage4["status"] != "COMMITMENTS_PUSHED":
        return "Run the frozen blame rule on a fresh opened English and Finnish pair and matched 720-letter shuffle."
    return "Run the frozen reader on lane 2’s sealed 720-letter commitments before opening the answers."


def close():
    stage0, stage1, stage2, stage3, stage4 = [read(OUT / f"STAGE{i}.json") for i in range(5)]
    fresh_gate = OUT / "STAGE4.json"
    fresh_gate_written = False
    if stage4 is None:
        assert not stage3 or stage3["status"] != "PASS" or left() < 4800
        reason = ("Fewer than 80 awake minutes remained" if stage3 and stage3["status"] == "PASS"
                  else "The development stage did not pass")
        stage4 = checkpoint(fresh_gate.stem, status="NOT_ADMITTED", reason=reason,
                            fresh_draws=0, sealed_commitments=0, sealed_searches=0)
        fresh_gate_written = True
    oracle = stage_cases("ORACLE_*.json")
    development = stage_cases("DEV_*.json")
    qualified = [row for row in (*oracle, *development) if row.get("grade", {}).get("qualifies")]
    next_item = next_task(stage1, stage2, stage3, stage4)
    intro = ("Readable synthetic practice text appeared. " if qualified else "No new readable practice text appeared. ")
    if stage1:
        count = sum(row.get("grade", {}).get("qualifies", False) for row in oracle
                    if row["label"].endswith("-exact"))
        intro += f"The exact-absent oracle read {count}/2 cases."
    else:
        intro += "The exact-absent oracle did not finish."
    intro += " The tracked sealed 83-card benchmark remains 840 supplied letters."
    pilot_summary = describe_pilot(stage2)
    stages = {str(i): item["status"] if item else "NOT_RUN" for i, item in enumerate(
        (stage0, stage1, stage2, stage3, stage4))}
    omitted = " ".join(
        f"Stage {i} was held by the previous gate."
        for i in (2, 3, 4) if stages[str(i)] == "NOT_RUN")
    if stage3 and stage3.get("shuffle_with_key"):
        omitted = f"A legal key for {stage3['shuffle_with_key']} stopped the development panel. " + omitted
    if stage3 and stage3.get("missing"):
        omitted += " The awake limit left development cases pending for " + ", ".join(stage3["missing"]) + "."
    if stage4["status"] == "NOT_ADMITTED":
        omitted += " The fresh pair and sealed commitments were held. " + stage4["reason"] + "."
    archived = stage0["site_encoding"] if stage0 else {}
    small = sum(row["legal_rows"] for row in archived.get("exhaustive", []))
    notes = ["# Freeing blamed move sites at 720 supplied letters", "", f"**{intro}**", "",
             "The new reader uses four shared site variables for the two transpositions of a move. "
             "It retains every saved v4w menu outside the free set and infers the reset names. "
             f"The preflight verified the dependency and input pins, nine-message replay, {small:,} legal "
             "small-deck moves, four admitted full-size rows and the 5 GiB footprint cap with a fatal 64 MiB control. "
             "The sealed archive answers stayed locked in lane 1. Pinned witnesses certified as matching all 1,027 "
             "letters supplied the grading references. [Preflight](../results/blame83_1757_20261125/STAGE0.json)", ""]
    if oracle:
        notes += ["## Oracle", "", cases_table(oracle), "", oracle_counters(oracle) +
                  " Every accepted read re-encrypted all nine messages under a legal key. "
                  "The two extra letters in the English control came from a seeded draw of correctly-menued letters. "
                  "[Oracle receipts](../results/blame83_1757_20261125/STAGE1.json)", ""]
    if stage2:
        used = sum(stage2["cpu_seconds"].values())
        pilots = {row["case"]: row for row in stage_cases("PILOT_*.json")}
        nulls = [tag for tag in pilots if "shuffle" in tag]
        controls = sum(pilots[tag]["witness"] is None for tag in nulls)
        pilot_summary += f" Finished baseline readers used {used:,.3f} CPU seconds."
        if nulls:
            pilot_summary += f" The frozen baseline found no key on {controls}/{len(nulls)} completed shuffles."
        notes += ["## Blame and development", "", pilot_summary +
                  " [Blame pilot](../results/blame83_1757_20261125/STAGE2.json)", ""]
    if development:
        notes += [cases_table(development), "", "An UNSAT result covers the selected free letters and "
                  "the retained saved menus. A cap leaves that search unresolved. "
                  "[Development](../results/blame83_1757_20261125/STAGE3.json)", ""]
    if omitted:
        notes += [omitted.strip(), ""]
    retained = sum(p.stat().st_size for p in WORK.rglob("*") if p.is_file())
    notes += [f"Kept {retained / (1 << 20):.1f} MiB of verified inputs, controls, solver outputs and logs for replay. "
              "All work used synthetic practice puzzles. [Closeout](../results/blame83_1757_20261125/CLOSEOUT.json)",
              "", f"NEXT: {next_item}", ""]
    REPORT.write_text("\n".join(notes))
    LEDGER.parent.mkdir(exist_ok=True)
    evidence = " ".join(
        f"{row['label']} {grade_text(row)}" + (f" in {cpu(row):.3f} CPU seconds" if cpu(row) is not None else "")
        + "." for row in oracle)
    focus = ("SIGNAL" if stage3 and stage3["status"] == "PASS" else "UNCLEAR" if qualified else "NOTHING")
    if stage1:
        first = f"The free-move oracle read {count} of two opened practice cases with exact re-encryption."
    else:
        first = "The opened practice oracle did not finish."
    second = "The sealed 83-card benchmark remains 840 supplied letters."
    if stage2:
        second = "The blame pilot " + ("finished" if stage2["status"] == "COMPLETE" else "reached the awake limit") + (
            " and the sealed 83-card benchmark remains 840 supplied letters.")
    ledger = ["# Step 1757 Tier 1 rows", "",
              f"{first} {second}", "",
              "| Tier | Step | Topic | Result | Evidence |", "| --- | --- | --- | --- | --- |",
              f"| 1 | 1757 | Free move sites on 83-card synthetic practice decks | {focus} | {evidence} |",
              f"| 1 | 1757 | Answer-free blame and matched controls | {stages['2']} / {stages['3']} | "
              f"{pilot_summary} {omitted.strip()} |", "",
              f"[Report](../BLAME83_20261125.md)", "", f"NEXT: {next_item}", ""]
    LEDGER.write_text("\n".join(ledger))
    checkpoint("CLOSEOUT", status="COMPLETE", stages=stages, readable=bool(qualified),
               sealed_supplied_letters=840, retained_bytes=retained, report=pin(REPORT), ledger=pin(LEDGER),
               next=next_item)
    files = [REPORT, LEDGER, OUT / "CLOSEOUT.json", SCRIPT / "b83_1757_close.py"]
    if fresh_gate_written:
        files.append(fresh_gate)
    publish("Close the 83-card blamed-move practice study", files)


if __name__ == "__main__":
    setup()
    close()
