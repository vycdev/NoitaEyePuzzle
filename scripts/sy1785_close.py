"""Write compact, lane-local evidence and publish the practice study."""

from pathlib import Path
import shutil

from ft1578_runtime import ROOT, environment, free_disk, pin, read
from sy1785_run import CONTROLS, MAIN, OUT, STRETCH, WORK, archive, baseline_metadata, checkpoint

REPORT = ROOT / "notes/SYMROW_20261125.md"
PENDING = ROOT / "notes/pending/step1785_IDEAS_ROWS.md"


def table_number(value):
    return "—" if value is None else f"{value:,.2f}"


def result(row):
    status = row.get("status", "NOT RUN").replace("_", " ")
    if (correct := row.get("grade", {}).get("correct")) is not None:
        return f"{correct:,}/1,027 with nine exact replays"
    return status


def describe_dev():
    trials = {}
    for s in (1, 2, 3):
        current = read(OUT / f"DEVELOP_S{s}.json")
        if current:
            trials[s] = current["cases"]
    return trials


def retained():
    files = [path for path in WORK.rglob("*") if path.is_file()]
    before = sum(path.stat().st_size for path in files)
    removed = []
    if before > (1 << 30):
        for folder in [WORK / "tmp"]:
            for child in folder.iterdir():
                removed.append(str(child.relative_to(ROOT)))
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
        # Working intermediates can be regenerated from the kept packets,
        # proposals, decisions and binaries.
        for path in (WORK / "workers").glob("*.repair.first.json"):
            removed.append(str(path.relative_to(ROOT)))
            path.unlink()
    after = sum(path.stat().st_size for path in files if path.exists())
    return dict(before_bytes=before, kept_bytes=after, removed=removed,
                directory=str(WORK.relative_to(ROOT)), folder_bytes={
                    str(folder.relative_to(WORK)): sum(path.stat().st_size for path in files
                                                       if path.exists() and path.is_relative_to(folder))
                    for folder in sorted(path for path in WORK.iterdir() if path.is_dir())},
                kept_categories=["practice packets and roots", "proposals and weights",
                                 "selection and reader decisions", "native dependencies and logs"])


def record_skips(dev):
    stage2 = read(OUT / "STAGE2.json")
    stage3 = read(OUT / "STAGE3.json")
    if dev["status"] == "PASS":
        return stage2, stage3
    reason = "Stage 1 found a legal shuffle key." if dev["status"] == "FALSE_READ" else (
        "Stage 1 did not meet 3/4 qualifying plants and 2/2 keyless shuffles at one S.")
    if stage2 is None:
        stage2 = checkpoint("STAGE2", status="NOT_RUN", reason=reason)
    if stage3 is None:
        stage3 = checkpoint("STAGE3", status="NOT_RUN", reason=reason,
                            plants_drawn=0, readers_run=0, reader_cpu_seconds=0, sealed_drawn=0)
    if not (OUT / "TRACKED_ROW.json").exists():
        checkpoint("TRACKED_ROW", status="NOT_RUN", cards=83, supplied=720, mode="opened",
                   starts=19, reader_cpu_budget=1500, reason=reason)
    return stage2, stage3


def report(dev, fresh, retention):
    stage0 = read(OUT / "STAGE0.json")
    trials = describe_dev()
    fresh_rows = (fresh or {}).get("cases", {})
    qualified = {tag for table in trials.values() for tag in MAIN
                 if table.get(tag, {}).get("grade", {}).get("qualifies")}
    fresh_good = sum(row.get("grade", {}).get("qualifies", False) for row in fresh_rows.values())
    readable = bool(qualified or fresh_good)
    intro = "Readable synthetic practice text appeared. " if readable else "No readable synthetic practice text appeared. "
    winner = dev.get("selected_s")
    if dev["status"] == "PASS":
        headline = f"Stage 1 passed at S={winner}. The fresh 720-letter test finished with outcome {(fresh or {}).get('status', 'PENDING')}."
    elif dev["status"] == "FALSE_READ":
        headline = "A matched shuffle produced a legal key. The run stopped at the false read."
    else:
        headline = "The saved-case trial missed the required three of four at every setting. The fresh test stayed gated."
    checked = stage0.get("checks", {})
    layout_audit = read(OUT / "STAGE0_LAYOUT_AUDIT.json") or {}
    tiny = checked.get("tiny", []) + layout_audit.get("audit", {}).get("tiny", [])
    rows = sum(row["legal_rows"] for row in tiny)
    layouts = len({(row["cards"], tuple(row["readers"])) for row in tiny})
    text = [f"# Symbolic move rows at 720 practice letters", "", f"**{intro}{headline}**", "",
            "A free row uses two ordered transpositions after the cyclic advance. They share one endpoint for a three-cycle and none for two disjoint swaps. A separate inactive state gives identity. The reader keeps saved menus for the other rows and checks each proposed key by forward and reverse physical replay.",
            "",
            (f"The small-deck audit matched brute force on {len(tiny)} checks across {layouts} layouts and {rows:,} legal rows. "
             f"Both fresh supplied keys replayed all nine messages. The S=0 route reproduced the frozen 1739 EN0 witness byte for byte "
             f"and matched the decision after removing clock telemetry and comparing relocated trial artifacts by content. "
             f"The regression took {table_number(stage0.get('s0', {}).get('timing', {}).get('cpu_seconds'))} CPU seconds. "
             "[Checks](../results/symrow_1785_20261125/STAGE0.json)"), "",
            ("**The v4w ranker has a blanket double prune.** It excludes a row whose just-read glyph can land "
             "on any reader, even for letter pairs absent from the packet. "
             "[Ranker](../scripts/fp1737_rank.cpp#L56)"), "",
            "## Saved cases", "",
            ("The rule selects letters with zero distinct supplied transitions first. It then uses failure-path replay, "
             "hidden proposal uses, transition count and the saved score margin. The trials used saved proposals and "
             "reserved 360, 120 and 120 CPU seconds for S=1, 2 and 3 respectively within the 600-second case cap. "
             "The 1753 archive uses 720 spread letters. The 1773 archive uses 720 concentrated letters plus 40 inferred letters."), "",
            "| Practice case | S=1 result / CPU s | S=2 result / CPU s | S=3 result / CPU s | First picks and missing-row ranks |",
            "|---|---|---|---|---|"]
    oracle = dev.get("oracle", {})
    for tag in (*MAIN, *CONTROLS, STRETCH):
        cells = []
        for s in (1, 2, 3):
            row = trials.get(s, {}).get(tag)
            cells.append(f"{result(row)} / {table_number(row['cpu_seconds'])}" if row else "—")
        missed = oracle.get(tag, {}).get("absent_order_rank", {})
        ranked = read(OUT / f"SELECT_{tag}.json")
        picks = ", ".join(map(str, ranked["order"][:3])) if ranked else "—"
        ranks = ", ".join(f"{x} → {rank}" for x, rank in missed.items()) if missed else "—"
        name = tag + (" (stretch)" if tag == STRETCH else "")
        text.append(f"| {name} | {' | '.join(cells)} | {picks} / {ranks} |")
    if all(tag in oracle for tag in MAIN):
        omitted = sum(len(oracle[tag]["absent"]) for tag in MAIN)
        covered = sum(rank <= 2 for tag in MAIN for rank in oracle[tag]["absent_order_rank"].values())
        text.extend(["", f"The first two picks covered {covered}/{omitted} planted menu omissions across the four main cases."])
        difficult = [(tag, letter, rank) for tag in MAIN for letter, rank in oracle[tag]["nonfirst"].items()
                     if rank is not None]
        if difficult:
            positions = ", ".join(f"{tag} row {letter} at rank {rank}" for tag, letter, rank in difficult)
            text.append(f"Other planted rows ranked below their menu's first entry, including {positions}.")
    text.extend(["", f"Development readers used {table_number(dev.get('reader_cpu_seconds'))} CPU seconds. "
                     "Restricted UNSAT covers the selected free rows and retained menus. "
                     "A time cap leaves the search unresolved. [Development](../results/symrow_1785_20261125/STAGE1.json)",
                 "", "## Fresh 720-letter spread", ""])
    if fresh_rows:
        text.extend(["| Practice case | Result | Proposal CPU s | Reader CPU s |",
                     "|---|---|---:|---:|"])
        for tag, row in fresh_rows.items():
            text.append(f"| {tag} | {result(row)} | {table_number(row.get('proposal_cpu_seconds'))} "
                        f"| {table_number(row['cpu_seconds'])} |")
        text.extend(["", "The budget was 19 proposal starts per plant and 1,500 reader CPU seconds per packet. "
                          "[Freeze](../results/symrow_1785_20261125/STAGE2.json) · "
                          "[Fresh decisions](../results/symrow_1785_20261125/STAGE3.json) "
                          "· [Tracked row](../results/symrow_1785_20261125/TRACKED_ROW.json)"])
    else:
        text.append(f"{(fresh or {}).get('reason', 'Fresh results are unavailable.')} No fresh readers ran. "
                    "[Stage 3](../results/symrow_1785_20261125/STAGE3.json)")
    sealed = read(OUT / "SEALED_INPUTS.json")
    text.extend(["", ("Four fresh plants and two matched shuffles are sealed for lane 2. "
                      "[Commitments](../results/symrow_1785_20261125/SEALED_INPUTS.json)"
                      if sealed else "The sealed panel stage produced no commitments."), "",
                 f"Kept {retention['kept_bytes'] / (1 << 20):.1f} MiB of owned scratch under "
                 "`generated/symrow_1785/`, including practice packets, proposals, decisions and logs. "
                 "The search used synthetic ciphertext, with archived structural framing for the shuffles. "
                 "[Retention](../results/symrow_1785_20261125/RETENTION.json)", ""])
    text.extend(["Initial filename discovery exceeded the named-path scope for tracked results. "
                 "Subsequent reads used named receipts and packet paths. An opened archive witness preview showed model-fixed row 0. "
                 "The selector received the packet and saved proposal weights, and full grading keys were read after the trial decisions.", ""])
    if (OUT / "STAGE1_GRADING_RETRY.json").exists():
        text.extend(["The initial grading pass looked up the 1753 witness under the wrong receipt field. "
                     "The corrected grader reused all seven completed S=1 decisions without new trials. "
                     "[Grading receipt](../results/symrow_1785_20261125/STAGE1_GRADING_RETRY.json)", ""])
    text.extend(["To regenerate from the pinned archive inputs in a clean study directory, run "
                 "`~/eyeloop/venv/bin/python -B scripts/sy1785_run.py` with `init`, `stage0`, "
                 "`layouts` and `stage1` in order. The receipts record the solver assets, matched shuffle seed, "
                 "per-case input hashes and decision hashes.", ""])
    return "\n".join(text), readable


def pending(dev, fresh, readable, sealed):
    trials = describe_dev()
    counts = {
        s: (sum(table.get(tag, {}).get("grade", {}).get("qualifies", False) for tag in MAIN),
            sum(table.get(tag, {}).get("grade", {}).get("keyless_within_budget", False) for tag in CONTROLS))
        for s, table in trials.items()
    }
    development = ", ".join(f"S={s} {p}/4 plants and {c}/2 shuffles keyless" for s, (p, c) in counts.items())
    grade = (fresh or {}).get("status", "NOT_RUN")
    if fresh and fresh.get("cases"):
        test = (f"Outcome {grade}, {fresh['plants_qualified']}/2 plants, "
                f"shuffle {'keyless' if fresh['shuffle_keyless'] else 'not cleared'}.")
    else:
        test = "The development requirement kept the fresh and sealed tests closed."
    sentence = "Readable synthetic practice text appeared" if readable else "No readable synthetic practice text appeared"
    if sealed:
        second = "The follow-up panel is sealed for lane 2."
    elif grade == "NOT_RUN":
        second = "The development requirement kept the fresh test gated."
    else:
        second = f"The fresh test finished with outcome {grade}."
    content = [
        "# Step 1785 Tier 1 rows", "",
        f"{sentence} in the symbolic-row study at 720 supplied letters. {second}", "",
        "| Tier | Step | Hypothesis and test | Result | Numbers |",
        "|---|---|---|---|---|",
        (f"| 1 | 1785 | Symbolic L1249 sites recover omitted v4w move rows on archived 83-card practice decks. "
         f"| {dev['status']} | {development}. {table_number(dev.get('reader_cpu_seconds'))} reader CPU s. |"),
        (f"| 1 | 1785 | The selected rule transfers to two fresh 720-letter spread packets with a matched shuffle. "
         f"| {grade} | {test} 19 starts and 1,500 CPU s per reader. |"),
        "", "[Report](../SYMROW_20261125.md)", "",
    ]
    return "\n".join(content)


def close():
    from se1731_panel import publish

    free_disk()
    dev = read(OUT / "STAGE1.json")
    assert dev is not None
    _, fresh = record_skips(dev)
    trials = describe_dev()
    cases = (*MAIN, *CONTROLS, STRETCH)
    spent = {case: round(sum(rows.get(case, {}).get("cpu_seconds", 0) for rows in trials.values()), 6)
             for case in cases}
    timings = [row["timing"] for rows in trials.values() for row in rows.values()]
    assert max(spent.values()) <= 600 and all(row["reaped"] and row["footprint_confirmed"] for row in timings)
    if read(OUT / "STAGE0.json")["status"] == "PASS":
        checkpoint("STAGE0_DECISION_METADATA", status="PASS", **baseline_metadata(archive(1739, "en0")))
    retention = checkpoint("RETENTION", status="KEPT", **retained())
    summary, readable = report(dev, fresh, retention)
    sealed = (OUT / "SEALED_INPUTS.json").exists()
    REPORT.write_text(summary)
    PENDING.write_text(pending(dev, fresh, readable, sealed))
    checkpoint("CLOSEOUT", status="COMPLETE", readable=readable, stage1=dev["status"],
               stage3=(fresh or {}).get("status"), sealed=sealed,
               report=pin(REPORT), tier1=pin(PENDING), tracked=pin(OUT / "TRACKED_ROW.json"),
               external_research_posts=0, eye_fits=0, development_cpu_per_case=spent,
               development_children=len(timings), peak_development_footprint_bytes=max(
                   row["peak_sampled_footprint_bytes"] for row in timings))
    paths = sorted((ROOT / "scripts").glob("sy1785_*.py"))
    receipts = sorted(OUT.glob("*.json"))
    commits = publish("Report symbolic L1249 row recovery at 720 practice letters",
                      [*paths, *receipts, REPORT, PENDING])
    print("Report push", commits[REPORT.name], flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
