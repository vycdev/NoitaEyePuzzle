"""Publish the session-two report, shared ledger and local retention receipt."""
from pathlib import Path
import subprocess
import sys

from ft1578_runtime import GIB, ROOT, environment, pin, read
from s83_1739_panel import MATCH, ORDER, PLANTS
from s83_1749_checks import OUT, WORK, checkpoint, clock
from s83_1749_close import bracket_costs, decimal, pre
from s83_1753_grade import DIAGNOSTICS, GRADE, ORACLE, TRACKED
from s83_1753_session import INTAKE, SESSION, STAGE0, STAGE1, commitments, require_time
from se1731_panel import confirm_pushed, git
import sh1723_run as frozen

REPORT = ROOT / "notes/BRACKET83_20261125.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "research-map.html"
LINK = "../results/bracket83_1749_20261125/"
RETENTION = OUT / "SESSION2_RETENTION.json"
CLOSE = OUT / "SESSION2_CLOSEOUT.json"
SCRIPTS = tuple(ROOT / f"scripts/s83_1753_{name}.py" for name in ("session", "grade", "close"))


def local_retention(grade, diagnostics):
    files = {path: path.stat().st_size for path in WORK.rglob("*") if path.is_file()}
    before = sum(files.values())
    total, removed = before, []
    # EN1's starts belong to session one. Keep them and every miss's starts.
    if grade and grade["cases"]["fi1"]["grade"]["qualifies"] and total > GIB:
        proposal = read(OUT / "PROPOSALS_fi1.json")
        winner = proposal["selection"]["index"]
        for start in proposal["starts"]:
            if start["index"] == winner:
                continue
            for key in ("proposal", "soft", "trace"):
                if key not in start or total <= GIB:
                    continue
                spec = start[key]
                path = ROOT / spec["path"]
                assert path.is_relative_to(WORK / "workers") and path.name.startswith("fi1-")
                if path in files:
                    assert pin(path) == spec
                    path.unlink()
                    total -= files[path]
                    removed.append(spec)
    return checkpoint(RETENTION.stem, SESSION, status="RECORDED", bytes_before=before,
                      retained_bytes=total, target_bytes=GIB, pruned=removed,
                      kept=["All sealed and opened packets and roots", "Four relocked answers and private seed",
                            "All decisions, used proposals, miss proposals and legal witnesses",
                            "Session-one EN1 starts and the 1739 and 1737 archives"],
                      oracle_progress=pin(ORACLE / "progress.json") if diagnostics else None,
                      packet_regeneration="scripts/s83_1749_reproduce.py opened or sealed in the eyeloop venv",
                      pruned_regeneration="Use the pinned FI1 projected packet, root, 19-start schedule, "
                                           "assets and s83_1739_work.py. For start 18 use completed start 17.")


def next_task(grade, stage):
    if not grade:
        return f"Resume at {stage['pending'][0].upper()} under the frozen 720-letter protocol."
    if grade["status"] == "PASS":
        return "Test a fresh opened 83-card English and Finnish pair at 675 supplied letters with the frozen solver."
    return "Test whether pooling prefix-compatible move rows across the 19 starts improves reads on a fresh 720-letter bilingual practice pair."


def summary(grade):
    if not grade:
        return "The sealed 720-letter panel is pending and the 83-card benchmark stays at 840 supplied letters."
    action = "passed" if grade["status"] == "PASS" else "fell short"
    number = 720 if grade["status"] == "PASS" else 840
    return (f"The sealed 720-letter panel {action} with {grade['qualified']} of four plants qualifying and "
            f"{grade['keyless']} of two shuffles yielding no key. The sealed 83-card benchmark is {number} supplied letters.")


def miss_line(tag, miss):
    split, oracle = miss["oracle"], miss["true_row_reader"]
    ranks = ", ".join(f"{row['letter']}={row['stored_rank'] if row['stored_rank'] is not None else 'absent'}"
                      for row in split["rows"]) or "none"
    if oracle["status"] == "REPLAY":
        outcome = f"The known-row reader recovered {oracle['correct']:,}/1,027 in {oracle['timing']['cpu_seconds']:.2f} CPU seconds."
    else:
        outcome = f"The known-row reader ended with {oracle['status'].lower().replace('_', ' ')}"
        if "timing" in oracle:
            outcome += f" after {oracle['timing']['cpu_seconds']:.2f} CPU seconds"
        outcome += "."
    return (f"- **{tag.upper()}** had {split['wrong_reset_names']} wrong reset names and {split['wrong_used_rows']} "
            f"wrong used rows. The menu omitted {split['absent_rows']} planted rows. Wrong-row menu ranks were {ranks}. "
            f"{outcome}")


def write_report(grade, stage, diagnostics, storage, following):
    bracket = read(OUT / "BRACKET.json")
    readable = bool(grade and grade["qualified"])
    lead = ("Readable practice text appeared. " if readable else "") + summary(grade)
    lines = ["# 83-card practice bracket and sealed 720-letter panel", "", f"**{lead}**", "",
             f"Session two started at {clock(SESSION)['start_utc']} and passed preflight with "
             f"{read(STAGE0)['free_bytes'] / GIB:.1f} GiB free. The 108 dependency pins, 18 sealed input pins, "
             f"saved EN1 proposal and worker receipt, and the pre-exec footprint controls passed. "
             f"[Preflight]({LINK}{STAGE0.name})", "",
             "Initial discovery listed tracked filenames in the bracket receipt directory through Git. "
             "Subsequent receipt access used named paths and frozen manifests. Evaluator files were outside that listing.", "",
             "The opened bracket supported 720 supplied letters. For the sealed panel, the same 19-start proposer "
             "and 1,500 CPU-second reader were used in order, with the EN1 proposal carried over. A practice text "
             "qualified at 1,007 of 1,027 matching letters with exact legal re-encryption of all nine messages. "
             f"[Frozen protocol]({LINK}SEALED_PROTOCOL.json)", "",
             "| Case | Result | Proposal CPU s | Reader CPU s | Hidden pre-read |",
             "| --- | --- | ---: | ---: | ---: |"]
    for count in bracket["rung_order"]:
        for row in bracket["rungs"][str(count)]["cases"].values():
            correct = row["grade"]["correct"]
            label = f"{correct:,}/1,027" if correct is not None else (
                "Stage cutoff" if row["status"] == "STAGE_LIMIT_IN_READER" else "No key")
            proposal, reader = bracket_costs(row)
            lines.append(f"| {row['case']} | {label} | {proposal} | {reader} | {pre(row)} |")
    row = bracket["shuffle"]
    lines.append(f"| {row['case']} | Keyless at cap | {decimal(row['proposal_cpu_seconds'])} | "
                 f"{decimal(row['cpu_seconds'])} | {pre(row)} |")
    for tag in ORDER:
        if grade:
            row = grade["cases"][tag]
        else:
            row = read(OUT / f"DECISION_{tag}.json")
        if row is None:
            pending = stage.get("pending_selected", {}).get(tag)
            proposal = decimal(read(ROOT / pending["path"])["cpu_seconds"]) if pending else "—"
            lines.append(f"| {tag} | Pending | {proposal} | — | — |")
            continue
        rating = row.get("grade", {})
        count = rating.get("correct")
        status = f"{count:,}/1,027" if count is not None else row["status"].lower().replace("_", " ")
        if tag in MATCH and row["witness"] is None:
            status = "Keyless at cap" if row["status"] == "TIME_CAP" else "Proved keyless"
        lines.append(f"| {tag} | {status} | {decimal(row['proposal_cpu_seconds'])} | "
                     f"{decimal(row['cpu_seconds'])} | {pre(row)} |")
    if grade:
        lines += ["", f"All six decisions were pushed before each of the four sealed answers was opened once. "
                  f"The answers were relocked after reading. [Grade]({LINK}GRADE.json)"]
    else:
        lines += ["", f"{stage['pending_reason']} [Handoff]({LINK}{STAGE1.name})"]
    if diagnostics:
        lines += ["", "### Where the selected proposals missed", "",
                  "Each miss received one ranked-reader replay, with true move rows fixed and reset names unknown. "
                  "The replay limit was 600 CPU seconds. Menu ranks are one-based.",
                  *[miss_line(tag, miss) for tag, miss in diagnostics["misses"].items()]]
        mismatches = diagnostics["cutoff_mismatches"]
        counts = "separated reads from misses across all eleven cases"
        if mismatches:
            counts = f"misclassified {', '.join(tag.upper() for tag in mismatches)} across the eleven cases"
        sealed = ("It separated the six sealed cases." if diagnostics["sealed_cutoff_separated_all"]
                  else "It also misclassified a sealed case.")
        lines += ["", f"The report-only cutoff of 30 hidden positions {counts}. {sealed} "
                  f"[All ranks and pre-read counts]({LINK}{DIAGNOSTICS.name})"]
    lines += ["", f"Kept {storage['retained_bytes'] / (1 << 20):,.1f} MiB of local scratch "
              f"with the packets, decisions, miss proposals and witnesses for replay. The 1739 and 1737 "
              f"archives stayed in place. [Retention]({LINK}{RETENTION.name})", "", f"NEXT: {following}", ""]
    REPORT.write_text("\n".join(lines))


def fold_pending(text):
    paths = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    additions = []
    for path in paths:
        spec = pin(path)
        suffix = f"{spec['path']} {spec['sha256']} -->"
        if suffix not in text:
            body = path.read_text().strip().replace("](../", "](")
            additions.append(f"<!-- FOLDED1753 {suffix}\n{body}")
        path.unlink()
    return paths, additions


def update_ledger(grade, diagnostics, stage, following):
    old = LEDGER.read_text()
    paths, additions = fold_pending(old)
    if grade:
        qualified, shuffles = grade["qualified"], grade["keyless"]
        benchmark = 720 if grade["status"] == "PASS" else 840
        if qualified:
            finding = "Readable text appeared in the practice puzzles."
        else:
            finding = "The solver produced no qualifying practice text in the sealed trial."
        result = f"{qualified}/4 plants qualified and {shuffles}/2 shuffles yielded no key."
        text = (f"{('Zero', 'One', 'Two', 'Three', 'Four')[qualified]} "
                f"of four practice puzzles reached the reading target.")
        control = {0: "Both shuffled controls yielded keys.", 1: "One shuffled control yielded no key.",
                   2: "Both shuffled controls yielded no key."}[shuffles]
        benchmark_text = ("The benchmark moves to seven hundred twenty supplied letters, and the next practice trial will use fewer clues."
                          if benchmark == 720 else "The benchmark stays at eight hundred forty supplied letters, and the next test will try a different way to rank possible moves.")
        sentences = ["We finished the sealed eighty-three-card practice trial.", text, finding, control,
                     benchmark_text]
        grade_link = f"[Grade]({LINK}GRADE.json)"
    else:
        benchmark = 840
        result = f"{len(stage['decision_commits'])}/6 decisions pushed with answers locked."
        sentences = ["We checked the saved files for the sealed eighty-three-card practice trial.",
                     "We used the saved English proposal without rerunning it.",
                     "The session ended before both remaining practice puzzles could be graded.",
                     "The saved decisions and locked answers are ready for continuation.",
                     "The benchmark stays at eight hundred forty supplied letters."]
        grade_link = f"[Handoff]({LINK}{STAGE1.name})"
    block = ["## Daily summary — November 25, 2026, step 1753", "", *sentences, "",
             "## Step 1753 · Sealed 83-card practice at 720 letters", "",
             "| Tier 1 ID | Hypothesis and test | Result | Evidence |", "| --- | --- | --- | --- |",
             "| 1753-CONTINUE83 | Verify the blind handoff and finish the frozen English and Finnish 720-letter readers. "
             f"| UNCLEAR | {result} {grade_link} |"]
    if diagnostics:
        matches = len(diagnostics["pre_reads"]) - len(diagnostics["cutoff_mismatches"])
        replays = sum(m["true_row_reader"]["qualifies"] for m in diagnostics["misses"].values())
        block.append(f"| 1753-ROW-ORACLE | Check the report-only hidden pre-read cutoff and replay misses with true rows supplied. "
                     f"| UNCLEAR | Cutoff classified {matches}/11 and {replays}/{len(diagnostics['misses'])} "
                     f"misses read with true rows. [Diagnostics]({LINK}{DIAGNOSTICS.name}) |")
    block += [f"| 1753-TRACKED | L1249 with 83 cards, floor readers, synthetic Eye geometry and unknown reset names and rows. "
              f"| {benchmark} supplied letters | Frozen 19-start v4w and 1,500 CPU-second reader. "
              f"[Tracked row]({LINK}TRACKED_ROW.json) |", "", f"NEXT: {following}", "",
              "[Report](BRACKET83_20261125.md)"]
    LEDGER.write_text("\n\n".join(["\n".join(block), *additions, old.rstrip()]) + "\n")
    return paths


def map_checks():
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], check=True, timeout=120)
    subprocess.run(["node", "tests/test_research_map.cjs"], check=True, timeout=90)


def push(title, paths):
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=45)
    git("commit", "-m", title)
    for _ in range(5):
        sent = git("push", "origin", "main", check=False)
        print(sent.stderr.decode().strip(), flush=True)
        if sent.returncode == 0:
            return
        require_time(45)
        git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Lane 1 closeout could not be pushed after five attempts")


def close():
    require_time()
    git("pull", "--rebase", "origin", "main")
    stage, grade, diagnostics = map(read, (STAGE1, GRADE, DIAGNOSTICS))
    frozen.lock_check(commitments(read(INTAKE)))
    assert confirm_pushed(STAGE0) and confirm_pushed(STAGE1)
    if grade:
        assert confirm_pushed(GRADE) and confirm_pushed(TRACKED)
        assert diagnostics and confirm_pushed(DIAGNOSTICS)
    else:
        assert stage["status"] == "HANDOFF"
    following = next_task(grade, stage)
    storage = local_retention(grade, diagnostics)
    write_report(grade, stage, diagnostics, storage, following)
    deletions = update_ledger(grade, diagnostics, stage, following)
    map_checks()
    require_time()
    checkpoint(CLOSE.stem, SESSION, status="GRADED" if grade else "HANDOFF",
               diagnostics=pin(DIAGNOSTICS) if diagnostics else None, next=following,
               folded=[str(p.relative_to(ROOT)) for p in deletions], map_tests="PASS",
               retention=pin(RETENTION), no_actual_eye_input=True, evaluator_paths_locked=True,
               input_discovery="Initial Git tree query listed tracked filenames in the named bracket results "
                               "directory. All receipt content reads used named paths and pinned manifests.")
    push("Report the graded 83-card 720-letter practice panel" if grade else
         "Report the sealed 83-card practice continuation handoff",
         [REPORT, LEDGER, MAP, RETENTION, CLOSE, *SCRIPTS, *deletions])
    # A lane may push ledger rows between the first pull and the closeout push.
    # After a rebase, fold those too without replacing the published report.
    while any((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        require_time(60)
        ledger = LEDGER.read_text()
        paths, additions = fold_pending(ledger)
        if additions:
            LEDGER.write_text(ledger.rstrip() + "\n\n" + "\n\n".join(additions) + "\n")
        map_checks()
        push("Fold newly arrived practice ledger rows", [LEDGER, MAP, *paths])
    print("Closeout commit", confirm_pushed(CLOSE), flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
