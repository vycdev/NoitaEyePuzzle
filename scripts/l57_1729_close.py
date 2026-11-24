"""Publish the 840-letter puzzle report and record retained lane-local artifacts."""
import os
from pathlib import Path

from ft1578_runtime import ROOT, awake, free_disk, pin, read
import l57_1729_ladder as ladder
import l57_1729_panel as panel
import l57_1729_run as run

REPORT = ROOT / "notes/LADDER57_840_20261124.md"
PENDING = ROOT / "notes/pending/step1729_IDEAS_ROWS.md"
RESULTS = "../results/ladder57_840_1729_20261124/"
PLANTS = ("en0", "fi0", "en1", "fi1")
SHUFFLE_NAMES = {"TIME_CAP": "capped without a key", "PROVED_KEYLESS": "proved keyless",
                 "LEGAL_KEY": "yielded a legal key"}


def retained():
    locked = {path for mode in ("opened", "sealed") for path in ladder.seals(mode)
              if path.exists() and not path.stat().st_mode & 0o777}
    large_files = []
    total = 0
    for folder, directories, names in os.walk(run.WORK):
        folder = Path(folder)
        directories[:] = [name for name in directories if folder / name not in locked]
        for name in names:
            path = folder / name
            size = path.stat().st_size
            total += size
            if size >= 1 << 20:
                large_files.append(pin(path))
    removed = []
    for log in sorted(run.TMP.glob("*.log"), key=lambda path: -path.stat().st_size):
        if total <= run.GIB:
            break
        record = pin(log)
        log.unlink()
        removed.append(record)
        total -= record["bytes"]
    return run.checkpoint("RETENTION", status="KEPT", accessible_bytes=total,
                          large_file_pins=large_files, removed=removed,
                          locked=[str(path.relative_to(ROOT)) for path in sorted(locked)],
                          kept="Packets, roots, answers, source provenance, proposals, soft arrays, witnesses, "
                               "raw decisions, worker timings and the memory guard. "
                               "Locked directories preserve the sealed input commitments.")


def reading(row):
    if row["route"] is None:
        if row["primary"] == row["repair"] == "TIME_CAP":
            return "No legal reading", "engine and repair capped"
        primary, repair = (row[field].lower().replace("_", " ") for field in ("primary", "repair"))
        return "No legal reading", f"engine {primary}, repair {repair}"
    routes = {"engine": "engine", "repair": "exact row repair"}
    return f"{row['correct']:,}/1,027", routes[row["route"]]


def split(row):
    d = row.get("diagnosis")
    if d is None:
        return ""
    absent = len(d["wrong_rows_absent_from_menu"])
    absent_used = len(d["wrong_whole_rows_absent_from_menu"])
    used = len(d["wrong_whole_rows"])
    wrong = len(d["wrong_rows"])
    return (f"The proposal had {d['reset_names_wrong']} wrong reset names and {wrong} wrong move rows "
            f"({used} used). The planted row was absent from the menu for {absent} of those errors "
            f"({absent_used} used). Supplied matches were {d['supplied_hits']}/840 in the proposal, "
            f"{d['names_fixed_hits']}/840 with planted names, {d['rows_fixed_hits']}/840 with planted rows, "
            f"and {d['both_fixed_hits']}/840 with both.")


def latest_decisions():
    commits = {}
    for label in panel.ORDER:
        path = panel.decision_path(label)
        commit = panel.existing_commit(path)
        if commit and panel.git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main",
                                check=False).returncode == 0:
            commits[label] = panel.confirm(path)
    return commits


def render(stage0, opened, grade, alt, session, commits, usage):
    items = []
    rows = []
    fi = opened["plants"]["fi0"] if opened else None
    if grade:
        passed = grade["status"] == "PASS"
        lead = (f"Frozen v3 {'passed' if passed else 'missed'} the sealed 840-letter test. "
                f"{grade['qualifying']} of 4 plants qualified and {grade['shuffle_keys']} of 2 shuffles yielded keys.")
        next_task = ("Test one fresh opened Finnish 57-card plant at 800 supplied letters with frozen v3 and a matched shuffle."
                     if passed else "Measure the exact candidate ranks of absent used rows on the sealed 840-letter misses.")
        labels = []
        items.extend(["| Sealed plant | Correct letters | Route | Certified differences |",
                      "| --- | ---: | --- | ---: |"])
        for label in PLANTS:
            row = grade["plants"][label]
            count, route = reading(row)
            res = len(row["residuals"]) if row["route"] else "—"
            items.append(f"| {label.upper()} | {count} | {route} | {res} |")
            labels.append(f"{label.upper()} {count} via {route}" if row["route"] else f"{label.upper()} yielded no reading")
        items.append("")
        for label in PLANTS:
            detail = split(grade["plants"][label])
            if detail:
                items.extend([f"{label.upper()} proposal. {detail}", ""])
        shuffle = " and ".join(f"{label[:2].upper()} {SHUFFLE_NAMES[status]}"
                               for label, status in grade["shuffles"].items())
        items.extend([f"Among the matched shuffles, {shuffle}. The 57-card benchmark is "
                      f"{grade['supplied_letter_benchmark']} supplied letters. "
                      f"[Grades]({RESULTS}GRADE.json)", ""])
        rows.append(("1729-LADDER57-SEALED", "Run frozen v3 on four fresh bilingual plants with matched shuffles.",
                     f"{grade['qualifying']}/4 qualified. " + ", ".join(labels) + f". Among shuffles, {shuffle}."))
    elif session:
        lead = (f"The opened Finnish control passed. {len(commits)} of six sealed decisions reached origin main. "
                "The answers remain locked for the next lane 3 session.")
        next_task = "Resume the sealed 840-letter panel under the same freeze and grade after all six decisions are pushed."
        remaining = ", ".join(label.upper() for label in session["remaining"])
        items.extend([f"{session['reason']} Remaining cases are {remaining}. "
                      f"[Resume commands]({RESULTS}SESSION1.json)", ""])
        rows.append(("1729-LADDER57-SEALED", "Run the frozen 840-letter panel before the closeout reserve.",
                     f"{len(commits)}/6 decisions pushed. Grading remains sealed."))
    elif alt:
        lead = ("The opened Finnish 840-letter control missed the practice threshold. "
                "The sealed benchmark stays at 899 supplied letters.")
        if fi["qualifying"]:
            lead = ("The opened Finnish 840-letter plant qualified and its matched shuffle yielded a key. "
                    "The sealed benchmark stays at 899 supplied letters.")
        next_task = ("Freeze one wider ranking cutoff and test it on fresh opened 57-card plants at 840 supplied letters."
                     if alt["fi"]["hidden_only"] < alt["fi"]["used_missing"] else
                     "Test whether hidden-only move rows can be recovered by exact repair on fresh opened 57-card plants at 840 letters.")
        lines = []
        for language in ("en", "fi"):
            row = alt[language]
            depths = ", ".join(f"row {item['row']} at {item['native_depth']:,} "
                               f"({item['root_admissible_depth']:,} root-admissible)"
                               for item in row["rows"]) or "none"
            lines.append(f"{language.upper()} {depths}, {row['hidden_only']}/{row['used_missing']} hidden-only")
        items.extend(["The opened proposals gave these native menu entry depths. " + ". ".join(lines) +
                      f". [Coverage receipt]({RESULTS}STAGE2_ALTERNATIVE.json)", ""])
        rows.append(("1729-LADDER57-COVERAGE", "Measure the rank of absent planted rows in both opened proposals.",
                     ". ".join(lines) + "."))
    else:
        blocked = read(panel.out("BLOCKER"))
        lead = (f"The 840-letter experiment stopped at {blocked['stage']}. {blocked['reason']}"
                if blocked else "The 840-letter experiment is incomplete.")
        next_task = ("Resume from the last completed 840-letter checkpoint once the recorded blocker is resolved.")
        if commits:
            items.extend([f"{len(commits)} of six decisions reached origin main. The answers remain locked.", ""])

    prechecks = []
    if stage0 and stage0["status"] == "PASS":
        prechecks.append("Frozen code matched step 1718. The English 840-letter witness replayed at "
                         "1,026/1,027 with exact reproduction of all nine messages. The 5 GiB guard "
                         f"rejected the allocation probe. [Precheck]({RESULTS}STAGE0.json)")
        rows.insert(0, ("1729-LADDER57-PRECHECK", "Replay the opened English witness and check frozen v3.",
                        "All nine messages reproduced, 1,026/1,027 correct, guard rejected the oversized allocation."))
    if fi:
        count, route = reading(fi)
        details = (f"Opened Finnish plant at 840 letters. {count} via {route}. "
                   if fi["route"] else f"Opened Finnish plant at 840 letters. {count} ({route}). ")
        if fi["route"]:
            residuals = len(fi["residuals"])
            difference = "1 letter difference" if residuals == 1 else f"{residuals} letter differences"
            details += f"Exact re-encryption of all nine messages certified {difference}. "
        verdict = SHUFFLE_NAMES[opened["shuffles"]["fi-shuffle"]]
        details += f"Its shuffle {verdict}. {split(fi)} [Opened receipt]({RESULTS}STAGE1.json)"
        prechecks.append(details)
        rows.insert(1, ("1729-LADDER57-OPENFI", "Run frozen v3 on one fresh opened Finnish 840-letter plant.",
                        f"{count}, {route}. Shuffle {verdict}. {split(fi)}"))
    if commits:
        f = panel.existing_commit(panel.out("PREREGISTRATION"))
        i = panel.existing_commit(panel.out("SEALED_INPUTS"))
        items.extend([f"Preregistration `{f[:9]}` and input seal `{i[:9]}` preceded all six search allocations. "
                      f"[Preregistration]({RESULTS}PREREGISTRATION.json) · [Input seal]({RESULTS}SEALED_INPUTS.json)\n\n"
                      "Pushed decisions in order. " +
                      ", ".join(f"{label.upper()} `{commit[:9]}`" for label, commit in commits.items()) + ".", ""])
    start = read(panel.out("START"))
    size = usage["retained_accessible_bytes"] / (1 << 20)
    report = ["# 57-card puzzle at 840 supplied letters · Step 1729", "", f"**{lead}**", ""]
    for paragraph in prechecks:
        report.extend([paragraph, ""])
    report += items
    report.extend(["All inputs were synthetic. The supplied-letter result is a practice benchmark.", ""])
    report.extend([f"The clock started at {start['start_utc']}. At closeout, {usage['awake_seconds']:,.1f} awake "
                   f"seconds had elapsed. {usage['workers_reaped']} reaped workers used "
                   f"{usage['worker_cpu_seconds']:,.3f} CPU seconds. Peak RSS was "
                   f"{usage['peak_rss_bytes'] / (1 << 30):.2f} GiB with at most "
                   f"{usage['max_sampled_threads']} sampled worker thread. "
                   f"Retained packets, locked answers, proposals and decisions in "
                   f"`generated/ladder57_840_1729/` ({size:.1f} MiB outside locked directories). "
                   f"[Resources]({RESULTS}CLOSEOUT.json) · [Retention]({RESULTS}RETENTION.json)", "",
                   f"NEXT: {next_task}", ""])
    pending = ["# Step 1729 · Tier 1 rows", "", lead, "",
               "| Tier 1 ID | Hypothesis and test | Verdict | Result |",
               "| --- | --- | --- | --- |"]
    pending.extend(f"| {ident} | {hypothesis} | UNCLEAR | {result} |"
                   for ident, hypothesis, result in rows)
    pending.extend(["", "[Report](../LADDER57_840_20261124.md)", ""])
    return "\n".join(report), "\n".join(pending)


def closeout():
    if awake() >= run.hard_end():
        raise TimeoutError("Four-hour closeout deadline reached")
    stage0 = read(panel.out("STAGE0"))
    stage1 = read(panel.out("STAGE1"))
    grade = read(panel.out("GRADE"))
    alt = read(panel.out("STAGE2_ALTERNATIVE"))
    session = read(panel.out("SESSION1"))
    run.checkpoint("CLOSEOUT_START", status="RUNNING", free_bytes=free_disk())
    if stage1:
        ladder.set_locked("opened", True)
    if panel.out("SEALED_INPUTS").exists():
        ladder.check_locked("sealed")
    keep = retained()
    commits = latest_decisions()
    usage = run.checkpoint("CLOSEOUT", status="REPORT_READY", **ladder.elapsed_cpu(),
                           retained_accessible_bytes=keep["accessible_bytes"],
                           decision_count=len(commits), sealed_grading=(
                               "AFTER_SIX_PUSHED" if grade else "PENDING" if session else "UNRUN"))
    report, pending = render(stage0, stage1, grade, alt, session, commits, usage)
    REPORT.write_text(report)
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text(pending)
    paths = [REPORT, PENDING, run.WORK / ".gitignore", *ladder.task_scripts(), *run.OUT.glob("*.json")]
    paths = [p for p in paths if panel.git("status", "--short", "--", p, capture=True).stdout.strip()]
    if paths:
        panel.v2.hard_end = run.hard_end
        panel.v2.publish("Report the step 1729 57-card 840-letter puzzle ladder", paths)
    commit = panel.confirm(REPORT)
    print("REPORT_PUSHED", commit, flush=True)
