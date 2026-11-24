"""Render the short practice report, retain evidence and publish only step files."""
import os

from c57_1734_run import OUT, TMP, WORK, initialize
from ft1578_runtime import GIB, ROOT, awake, pin, read
import l57_1729_panel as panel
import l57_1729_run as ladder

REPORT = ROOT / "notes/TOP8_57_20261124.md"
PENDING = ROOT / "notes/pending/step1734_IDEAS_ROWS.md"
LINK = "../results/top8_57_1734_20261124/"


def get(name):
    return read(OUT / f"{name}.json") or {}


def row_stats():
    rows = [get(f"RANKS_OPENED_{lang.upper()}") for lang in ("en", "fi")]
    return [(receipt["case"].upper().removeprefix("OPENED-"), row)
            for receipt in rows if receipt for row in receipt["rows"]]


def clock_and_retention():
    assert awake() < ladder.hard_end()
    ladder.checkpoint("CLOSEOUT_START", status="RUNNING")
    timings = [read(path) for path in sorted(TMP.glob("*.timing.json"))]
    assert all(row["reaped"] for row in timings)
    excluded = []
    files = []
    for folder, dirs, names in os.walk(WORK):
        for dirname in dirs[:]:
            path = WORK.joinpath(folder, dirname)
            if path.stat().st_mode & 0o777 == 0:
                excluded.append(str(path.relative_to(ROOT)))
                dirs.remove(dirname)
        files.extend(WORK.joinpath(folder, name) for name in names)
    total = sum(path.stat().st_size for path in files)
    removed = []
    for candidate in sorted((p for p in files if p.parent == TMP and p.suffix == ".log"),
                            key=lambda path: -path.stat().st_size):
        if total <= GIB:
            break
        receipt = pin(candidate)
        candidate.unlink()
        total -= receipt["bytes"]
        removed.append(receipt)
    return ladder.checkpoint(
        "CLOSEOUT", status="READY", reaped_workers=len(timings),
        cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
        peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
        peak_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
        interrupted_workers=sum(row["watchdog"] == "interrupted" for row in timings),
        retained_accessible_bytes=total, locked=excluded, removed=removed,
        retained="Task-local packets, proposals, menus, native receipts, timings and legal witnesses. "
                 "Any sealed packets and evaluator commitments remain local.")


def outcome(result, *, shuffle=False):
    if not result:
        return "Unrun"
    if shuffle:
        status = {"TIME_CAP": "No key at cap", "PROVED_KEYLESS": "Proved keyless",
                  "LEGAL_KEY": "Legal key"}.get(result["status"], result["status"])
        return f"{status} ({result['cpu_seconds']:.1f} CPU s)"
    grade = result["grade"]
    count = grade["correct"] if "correct" in grade else None
    if count is not None:
        status = f"{count:,}/1,027"
    elif grade.get("route"):
        status = "Legal replay, grade unavailable"
    else:
        status = "No legal read"
    return f"{status} ({result['timing']['variant_only']:.1f} CPU s)"


def archived_v3(label):
    folder = ROOT / "results/ladder57_840_1729_20261124"
    name = label.upper().replace("-", "_")
    case = read(folder / f"DECISION_{name}.json")["case"]
    if label.endswith("-shuffle"):
        return outcome(dict(status=case["status"], cpu_seconds=case["timing"]["cpu_seconds"]), shuffle=True)
    grade = read(folder / "GRADE.json")["plants"][label]
    cpu = sum(case[arm].get("timing", {}).get("cpu_seconds", 0) for arm in ("primary", "repair"))
    return outcome(dict(grade=grade, timing=dict(variant_only=cpu)))


def main():
    initialize()
    stats = clock_and_retention()
    stage0, stage1, stage2, stage3, opt = (get(name) for name in (
        "STAGE0", "STAGE1", "STAGE2", "STAGE3", "STAGE_800"))
    opened = stage3.get("opened", get("OPENED_840_PROGRESS").get("opened", {}))
    archived = stage3.get("archive", get("ARCHIVE_840_PROGRESS").get("archive", {}))
    sealed = get("SEALED_800_INPUTS")
    barrier = get("ENGINE_BARRIER")
    completed = stage1.get("trials", {})
    readable = any(item.get("qualifying", False) for case in completed.values()
                   for item in case.values())
    readable |= any(row["grade"].get("route") is not None
                    for case in opened.values() for row in case.get("variants", {}).values())
    readable |= any(row.get("grade", {}).get("route") is not None for row in archived.values())

    if stage3.get("status") == "PASS":
        lead = "V6 passed the held-out 840-letter comparison."
    elif stage3.get("status") == "MISS":
        en1 = archived.get("en1", {}).get("grade", {})
        if en1.get("grading_blocker"):
            lead = "V6 recovered a legal EN1 key. The 840-letter pass rule remains unverified because EN1's answer is locked."
        else:
            lead = "V6 missed the held-out 840-letter pass rule."
    elif stage3.get("status") == "SKIPPED_NO_EFFECT":
        lead = "The opened controls gave no basis to freeze a v6 rule."
    else:
        lead = "The 840-letter comparison stopped before all required trials completed."
    if readable:
        lead = "Readable synthetic text appeared. " + lead
    if sealed:
        next_task = "Run the frozen four-plant 800-letter v6 panel with both matched shuffles."
    elif opt.get("status") == "MISS":
        next_task = "Test whether two-row changes guided by hidden-read failures improve fresh opened 800-letter plants."
    else:
        next_task = "Test whether two-row changes guided by hidden-read failures improve fresh opened 840-letter plants."

    lines = ["# First eight choices in 57-card practice · Step 1734", "", f"**{lead}**", ""]
    if stage0.get("status") == "PASS":
        lines += [
            "Frozen v3 and the v5 menu matched their receipts. A fresh known-key plant and the step 1732 "
            "Finnish witness replayed all nine messages exactly. The 5 GiB pre-exec guard rejected the "
            f"oversized allocation. [Precheck]({LINK}STAGE0.json)", ""]
    elif stage0:
        lines += [f"Precheck failed. {stage0['reason']} [Precheck]({LINK}STAGE0.json)", ""]

    if barrier:
        v3_run, v5_run = barrier["runs"]["v3"], barrier["runs"]["v5"]
        cuts = ", ".join(str(v) for v in v5_run["cutoff_by_missing_row"].values())
        lines += [
            f"EN1 completed one assumption-core round in both archived engines. Their second round "
            f"capped while the three missing rows were at depths {cuts}. V5 spent "
            f"{v5_run['build_seconds']:.1f} awake seconds building the base formula and added "
            f"{v5_run['added_clauses']-v3_run['added_clauses']:,} clauses over v3. The unfinished "
            f"second query yielded no core to open more choices. [Engine trace]({LINK}ENGINE_BARRIER.json)", ""]
    ranks = row_stats()
    if ranks:
        lines += ["| Opened row | Smoother | Adopted v3 score | Glyph path | Conditional suffix | V5 menu |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"]
        lines += [
            f"| {language} {row['letter']} | {row['smoother_rank']:,} | {row['adopted_root_rank']:,} | "
            f"{row['glyph_path_rank']:,} | {row['suffix_rank']:,} | {row['v5_rank']:,} |"
            for language, row in ranks]
        controls = [get(f"RANKS_{lang}_SHUFFLE") for lang in ("EN", "FI")]
        lines += ["", "Conditional suffix ranks count following supplied glyph hits up to the next use, "
                  "then successor root support, with the other rows and the prefix deck fixed. "
                  f"The same scoring covered {sum(len(row.get('rows', [])) for row in controls)} reference rows "
                  f"on the two shuffles. [English]({LINK}RANKS_OPENED_EN.json) · "
                  f"[Finnish]({LINK}RANKS_OPENED_FI.json) · "
                  f"[Shuffle references]({LINK}STAGE1.json)", ""]
    if completed:
        def describe(row):
            answer = f"{row['correct']:,}/1,027" if row["correct"] is not None else "Cap"
            return f"{answer} ({row['timing']['cpu_seconds']:.1f} CPU s)"

        lines += ["| Opened case | Planted rows moved to choice 2 | Start all cuts at 32 |",
                  "| --- | --- | --- |"]
        for lang in ("en", "fi"):
            case = completed["opened-"+lang]
            lines.append(f"| {lang.upper()} | {describe(case['forced'])} | {describe(case['depth32'])} |")
        lines += ["", "Both arms had 125 awake seconds. The English planted choices were still beyond "
                  f"depth 32 in the v5 menu. [Controlled runs]({LINK}STAGE1.json)", ""]
    if stage2.get("status") == "PUSHED":
        calibration = [get(f"CALIBRATION_OPENED_{language}") for language in ("EN", "FI")]
        coverage = ", ".join(
            f"{item['old_used_head']} to {item['new_used_head']} of {item['used']} in {language}"
            for item, language in zip(calibration, ("EN", "FI"), strict=True) if item)
        change = ("V6 interleaves choices that improve supplied support under a root-legal reset, then "
                  "uses physically possible hidden runs to score equal supplied support. "
                  "It preserves the menu size and the starting key."
                  if stage2["variant"] == "reset-suffix-interleave" else
                  "V6 starts the whole-message search at depth 32 using the same v3 menus.")
        if coverage:
            change += f" Opened top-eight coverage moved from {coverage}."
        lines += [f"{change} Pushed as `{stage2['revision'][:9]}` before the fresh draw. "
                  f"[Rule]({LINK}MENU_RULE_V6.json)", ""]
    if opened or archived:
        lines += ["| 840-letter case | V3 search | V6 search and ordering |",
                  "| --- | --- | --- |"]
        for label, row in opened.items():
            shuffle = label == "shuffle"
            arms = row if shuffle else row["variants"]
            lines.append(f"| Fresh {label.upper()} | {outcome(arms.get('v3'), shuffle=shuffle)} | "
                         f"{outcome(arms.get('v6'), shuffle=shuffle)} |")
        for label in ("en1", "en0", "fi0", "en-shuffle", "fi-shuffle"):
            row = archived.get(label)
            if row is None:
                continue
            lines.append(f"| 1729 {label.upper()} | {archived_v3(label)} | "
                         f"{outcome(row, shuffle=label.endswith('-shuffle'))} |")
        prep = ", ".join(f"{lang.upper()} {case['shared_proposal_cpu_seconds']:.1f}"
                         for lang, case in opened.items() if lang != "shuffle")
        lines += ["", (f"Shared v3 preparation took {prep} CPU seconds. " if prep else "") +
                  "Shuffle timings cover the 180-second search allocations. "
                  "Every read used a legal key that re-encrypted all nine messages. "
                  "The archived EN1 evaluator permissions stayed locked. "
                  f"[Comparison]({LINK}STAGE3.json)", ""]
    if opt.get("opened"):
        rows = opt["opened"]
        readings = ", ".join(f"{lang.upper()} {outcome(case['variants']['v6'])}"
                             for lang, case in rows.items() if "v6" in case.get("variants", {}))
        control = outcome(rows.get("shuffle", {}).get("v6"), shuffle=True)
        lines += [f"At 800, {readings}. Shuffle {control.lower()}. "
                  f"[800-letter check]({LINK}STAGE_800.json)", ""]
    elif opt:
        lines += [f"The 800-letter comparison was {opt['status'].lower().replace('_', ' ')}. "
                  f"{opt.get('reason', '')} [800-letter checkpoint]({LINK}STAGE_800.json)", ""]
    if sealed:
        lines += [f"The four 800-letter plants and two shuffles were sealed for a later run. "
                  f"[Commitments]({LINK}SEALED_800_INPUTS.json)", ""]
    elif opt:
        lines += ["No 800-letter freeze was pushed.", ""]
    if get("BLOCKER"):
        row = get("BLOCKER")
        lines += [f"{row['stage']} stopped. {row['reason']} [Checkpoint]({LINK}BLOCKER.json)", ""]

    lines += [f"Started {get('START').get('start_utc', 'unknown')} and reached closeout at "
              f"{stats['awake_seconds']:,.0f} awake seconds. {stats['reaped_workers']} reaped workers used "
              f"{stats['cpu_seconds']:,.1f} CPU seconds with peak RSS {stats['peak_rss_bytes']/GIB:.2f} GiB "
              f"and at most {stats['peak_threads']} sampled worker thread. Retained packets, menus, "
              f"replays and timings ({stats['retained_accessible_bytes']/(1 << 20):.1f} MiB outside "
              f"any locked evaluator). [Retention]({LINK}CLOSEOUT.json)", "", f"NEXT: {next_task}", ""]
    REPORT.write_text("\n".join(lines))

    pending = ["# Step 1734 · Tier 1 rows", "",
               ("Moving the planted English rows to the front recovered the complete text, while "
                "opening 32 choices at startup reached the time cap." if completed else
                "The opened ordering investigation was incomplete."),
               ("V6 replayed EN1 and its locked evaluator left the character count unverified."
                if archived.get("en1", {}).get("grade", {}).get("grading_blocker") else
                lead.removeprefix("Readable synthetic text appeared. ")), "",
               "| Tier 1 ID | Hypothesis and test | Verdict | Result |",
               "| --- | --- | --- | --- |",
               "| 1734-TOP8-ORACLE | Test ordering and initial depth on opened plants | UNCLEAR | "
               + ("Forced English 1,027/1,027 and depth-32 capped. Finnish 1,026/1,027 in both arms. |"
                  if completed else "See precheck and stage receipts. |"),
               "| 1734-TOP8-V6 | Freeze an answer-free rule and compare fresh bilingual 840-letter "
               "plants with matched shuffles | UNCLEAR | " + lead + " |"]
    if opt:
        status = opt["status"].replace("_", " ").lower()
        pending.append("| 1734-TOP8-800 | Test v6 on fresh 800-letter English and Finnish plants "
                       f"and a matched shuffle | UNCLEAR | {status}. |")
    pending += ["", "[Report](../TOP8_57_20261124.md)", ""]
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text("\n".join(pending))
    paths = [REPORT, PENDING, WORK / ".gitignore",
             *(ROOT / "scripts").glob("c57_1734_*.py"), *OUT.glob("*.json")]
    modified = [path for path in paths if panel.git("status", "--short", "--", path,
                                                    capture=True).stdout.strip()]
    if modified:
        revision = panel.publish("Report the first-eight 57-card v6 ordering study", REPORT,
                                 *(path for path in modified if path != REPORT))
    else:
        revision = panel.confirm(REPORT)
    print("REPORT_PUSHED", revision, flush=True)


if __name__ == "__main__":
    main()
