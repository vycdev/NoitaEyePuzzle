"""Write the reset experiment handoff from its compact receipts."""


from fl1714_stock import EXHAUSTED
from rf1717_audit import audit
from rf1717_opened import REPORT
from rf1717_runtime import OUT, ROOT, WORK, boundary, checkpoint, pin, read

PENDING = ROOT / "notes/pending/step1717_IDEAS_ROWS.md"
NEXT = ("Interleave score-guided suffix search across the 62 valid Finnish prefix leaves "
        "with one shared budget.")
RECEIPTS = "../results/resetfix37_1717_20261124"


def label(status):
    if status in EXHAUSTED:
        return "exhausted"
    if status == "TIME_CAP":
        return "capped"
    return status.lower().replace("_", " ")


def report(retained_bytes):
    opened = read(OUT / "rf1717_stage1.json")
    assert opened["status"] == "FALLBACK_DID_NOT_PASS"
    domain = read(OUT / "rf1717_domain_audit.json")
    diagnosis = read(OUT / "rf1717_diagnosis.json")
    resources = read(OUT / "rf1717_resources.json")
    fallback = opened["plants"]["fi-720"]["fallback"]
    verdicts = [label(row["status"]) for row in opened["shuffles"].values()]
    assert len(verdicts) == 2
    lines = [
        "# 37-card reset repair · Step 1717", "",
        "**All three English practice readings stayed exact. The Finnish 720-letter search stayed at "
        "989/1,027, so the fallback was not adopted and the fresh panel was not drawn.**", "",
        "The run started at 03:44:48 UTC with 150 GiB free and used synthetic practice inputs. "
        "Four known-key controls passed. Replaying the retained 720-letter first keys reproduced both "
        "selected keys, resets, exact accuracy, and all fixed-reset ending counts and scores. "
        f"[Preflight]({RECEIPTS}/rf1717_stage0.json)", "",
        "| Supplied | Language | Correct / 1,027 | Route | Recheck CPU s |",
        "| ---: | --- | ---: | --- | ---: |",
    ]
    for tag in ("en-720", "fi-720", "en-660", "en-600"):
        lang, count = tag.split("-")
        row = opened["plants"][tag]
        lines.append(f"| {count} | {lang.upper()} | {row['grade']['correct']} | {row['route']} | "
                     f"{row['recheck_cpu_seconds']:.2f} |")
    for lang in ("en", "fi"):
        row = opened["shuffles"][lang]
        lines.append(f"| {row['rung']} | {lang.upper()} shuffle | — | {label(row['status'])} | "
                     f"{row['cpu_seconds']:.2f} |")
    lines.extend([
        "",
        "The plant CPU figures cover ending replays and any reset search from the retained step 1714 "
        "first keys. Each shuffle got the original 14-arm schedule with the retained, identical-prefix "
        f"proposal. [Opened recheck]({RECEIPTS}/rf1717_stage1.json)", "",
        "## Diagnosis", "",
        "| Reset slot | Start votes for planted / 16 | Planted vote rank | Replay support rank |",
        "| ---: | ---: | ---: | ---: |",
    ])
    for row in diagnosis["reset"]:
        lines.append(f"| {row['site']} | {row['correct_start_count']} | "
                     f"{row['planted_name_vote_rank']['rank']} | {row['supplied_support_rank']['rank']} |")
    lines.extend([
        "",
        "Reset support ranks put the least-supported slot first. Every planted replacement was tied "
        "at rank 2 of 37 under fixed-row replay support, with zero supporting supplied paths. "
        "Fifteen starts had the same contradiction core, rows 5, 11 and 22. The exact first replay "
        "had no supplied-position contradiction. Row 11 matches the planted row.", "",
        "| Move row | Planted menu rank | Contradiction-core rank | Replay support rank |",
        "| ---: | ---: | ---: | ---: |",
    ])
    for row in diagnosis["rows"]:
        lines.append(f"| {row['row']} | {row['selected_start_planted_menu_rank']:,} | "
                     f"{row['contradiction_core_rank']['rank']} | {row['supplied_support_rank']['rank']} |")
    lines.extend([
        "",
        "No start proposed any of the seven planted rows. The receipts include vote ties, supplied path "
        f"counts and ranks for individual move cells. [Ranks]({RECEIPTS}/rf1717_diagnosis.json) "
        f"[Reset cores]({RECEIPTS}/rf1717_domain_audit.json)", "",
        "## One reset search", "",
        "Changing the common opening row can change the physical reset while preserving the deck "
        "after the first update. The search triggered below −5.5 log₂ per hidden endpoint, released "
        "the opening row and unpinned rows used at most once in the supplied continuation, and kept "
        "the existing language table. Adoption required a different legal reset, exact re-encryption "
        "of all nine messages, all supplied letters, and a score at or above the trigger. "
        f"[Declaration]({RECEIPTS}/rf1717_stage1_rule.json)", "",
        f"The search took {fallback['timing']['cpu_seconds']:.2f} CPU seconds and checked "
        f"{fallback['distinct_readings']:,} distinct readings over {fallback['legal_keys']:,} legal keys. "
        f"The opened answer confirms that the planted key lies in the released domains. "
        f"{domain['suffix_node_limited_leaves']} of {domain['prefix_leaves']} supplied-path leaves "
        "reached the 4,096-node suffix limit. The maximum score stayed at −1,802.708 log₂, "
        f"193.970 below the planted score. [Domain audit]({RECEIPTS}/rf1717_domain_audit.json)", "",
        f"Total measured child CPU was {resources['cpu_seconds']:,.1f} seconds, including the repeated "
        "preflight controls. The preflight adapter was corrected for the retained receipt format "
        f"before the exact comparisons passed. Kept {retained_bytes / (1 << 20):.1f} MiB locally, "
        "including four replay keys, timing receipts and the built search for verification. "
        f"[Resources]({RECEIPTS}/rf1717_resources.json)", "",
        f"NEXT: {NEXT}", "",
    ])
    REPORT.write_text("\n".join(lines))
    PENDING.parent.mkdir(exist_ok=True)
    PENDING.write_text(
        "# Step 1717 Tier 1 rows\n\n"
        "The new reset search did not improve the opened Finnish 720-letter reading of 989/1,027. "
        "All three English readings stayed exact and the failed Finnish recheck stopped the planned fresh panel.\n\n"
        "| Idea | Test | Result |\n| --- | --- | --- |\n"
        "| 1717-RESET-REPLAY | Check supplied-key controls and both retained 720-letter ending decisions. "
        "| Four controls passed and both original decisions matched exactly. |\n"
        "| 1717-RESET-TRANSPORT | Release the shared opening reset and sparse rows after a "
        "low-scoring ending. | UNCLEAR, 989/1,027 Finnish, 23/62 suffix branches reached their node limit. |\n"
        f"| 1717-RESET-NULL | Rerun the full opened shuffle schedules. | EN {verdicts[0]}, FI {verdicts[1]}. |\n"
        "| 1717-SEALED | Freeze only with a qualifying opened Finnish result. | Stage 2 and Stage 3 skipped. |\n\n"
        "[Report](../RESETFIX37_20261124.md)\n"
    )


def close():
    boundary("closeout")
    audit()
    (WORK / "assets/rf1717_draft.cpp").unlink(missing_ok=True)
    bulk = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    assert bulk <= 1 << 30, "Prune disposable task-local bulk before closeout"
    report(bulk)
    resources = read(OUT / "rf1717_resources.json")
    checkpoint("closeout", status="COMPLETE", retained_bytes=bulk,
               reason="Retained selected replay keys, source, executable and owned receipts for verification.",
               stage2="NOT_ENTERED_OPENED_FI_MISS", stage3="NOT_ENTERED_OPENED_FI_MISS",
               sealed_input_count=0, cpu_seconds=resources["cpu_seconds"],
               report=pin(REPORT), pending=pin(PENDING))


if __name__ == "__main__":
    close()
