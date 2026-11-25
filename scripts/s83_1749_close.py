"""Record the bracket and sealed progress in the shared practice-puzzle ledger."""
from pathlib import Path
import subprocess
import sys

import sh1723_run as frozen
from ft1578_runtime import GIB, ROOT, awake, environment, pin, read
from s83_1739_panel import MATCH, ORDER
from s83_1749_checks import OUT, WORK, checkpoint, clock, deadline
from se1731_panel import checked, confirm_pushed, git

REPORT = ROOT / "notes/BRACKET83_20261125.md"
LEDGER = ROOT / "notes/IDEAS.md"
LINK = "../results/bracket83_1749_20261125/"


def score(row):
    return row.get("grade", {}).get("correct")


def miss(row):
    oracle = row.get("grade", {}).get("oracle")
    if not oracle:
        return "—"
    return f"{oracle['wrong_reset_names']} reset names, {oracle['wrong_used_rows']} used rows, {oracle['absent_rows']} absent"


def pre(row):
    record = row.get("pre_read")
    return f"{record['hidden_positions']}/{record['hidden_total']}" if record else "—"


def decimal(value):
    return "—" if value is None else f"{value:,.2f}"


def bracket_costs(row):
    proposal = decimal(row.get("proposal_cpu_seconds"))
    reader = decimal(row.get("cpu_seconds"))
    if row.get("completed_starts"):
        starts = read(checked(row["completed_starts"]))
        finished = sum(start["timing"]["cpu_seconds"] for start in starts)
        proposal = f"{decimal(finished)} ({len(starts)}/19 starts)"
    if row["status"] == "STAGE_LIMIT_IN_READER":
        phases = read(WORK / "workers" / f"{row['case']}.phases.json") or {}
        if phases:
            reader = f"{decimal(sum(phase['timing']['cpu_seconds'] for phase in phases.values()))} (finished phases)"
    return proposal, reader


def next_step(bracket, grade, pending):
    if pending:
        return f"Resume the sealed {bracket['r_star']}-letter panel at {pending[0]} and grade after all six decisions are pushed."
    if grade and grade["status"] == "PASS":
        rung = 570 if bracket["r_star"] == 630 else 675 if bracket["r_star"] == 720 else 750
        return f"Test a fresh opened 83-card pair at {rung} supplied letters with the same v4w settings."
    if grade:
        return "Replay the sealed misses with the planted reset names and move rows supplied one at a time."
    if bracket["lowest_opened_pair_read"]:
        return f"Repeat the {bracket['lowest_opened_pair_read']}-letter opened check with a full shuffle window reserved."
    return "Test a fresh opened 810-letter pair and compare the used move menus on misses."


def retained(bracket, final_grade, pending, session):
    """Prune only this step's nonselected successful starts when space calls for it."""
    files = {path: path.stat().st_size for path in WORK.rglob("*") if path.is_file()}
    before = sum(files.values())
    total = before
    previous = read(OUT / "RETENTION.json") or {}
    removed = previous.get("pruned", [])
    keep = set()
    for tag in pending:
        keep.add(tag)
    for rung in bracket["rungs"].values():
        for result in rung["cases"].values():
            if not result.get("grade", {}).get("qualifies"):
                keep.add(result["case"])
    for tag in ORDER:
        if not final_grade or not final_grade["cases"][tag]["grade"].get("qualifies", False):
            keep.add(tag)
    if total > GIB:
        cases = [f"open-{lang}{rung}" for rung in bracket["rung_order"] for lang in ("en", "fi")] + list(ORDER)
        for tag in cases:
            if tag in keep or total <= GIB:
                continue
            proposal = read(OUT / f"PROPOSALS_{tag}.json")
            if not proposal or proposal["status"] != "SELECTED":
                continue
            for start in proposal["starts"]:
                if start["index"] == proposal["selection"]["index"] or total <= GIB:
                    continue
                for field in ("proposal", "soft", "trace"):
                    if field in start:
                        spec = start[field]
                        path = ROOT / spec["path"]
                        if path in files and path.exists() and path.is_relative_to(WORK):
                            removed.append(spec)
                            path.unlink()
                            total -= files[path]
    return checkpoint("RETENTION", session, status="RECORDED", original_bytes=max(before, previous.get("original_bytes", 0)), retained_bytes=total,
                      pruned=removed, preserved_miss_or_pending_starts=sorted(keep),
                      kept=["All sealed and opened packets and roots", "Locked evaluator files and seed commitment",
                            "Decisions and legal replay witnesses", "Selected proposal weights and all miss proposals",
                            "Step 1739 and 1737 archives and prior studies"],
                      regeneration=dict(python="/Users/vycdev/eyeloop/venv/bin/python -B",
                          dependencies="Python 3.12 with NumPy and the frozen v4w macOS assets",
                          reproduce_opened="scripts/s83_1749_reproduce.py opened",
                          reproduce_sealed_after_grade="scripts/s83_1749_reproduce.py sealed",
                          opened_seeds="OPENED_INPUTS.json", sealed_seeds="Locked private seed commitment in SEALED_INPUTS.json"))


def report(bracket, grade, stage, storage, next_task):
    rstar = bracket["r_star"]
    pending = stage.get("pending", [])
    opened_rows = [row for count in bracket["rung_order"] for row in bracket["rungs"][str(count)]["cases"].values()]
    readable = any(score(row) is not None and score(row) >= 1007 for row in opened_rows)
    intro = "Readable synthetic text appeared." if readable else "The opened bracket produced no qualifying synthetic reading."
    if grade:
        outcome = (f" At {rstar} supplied letters, {grade['qualified']}/4 sealed plants qualified and "
                   f"{grade['keyless']}/2 shuffles yielded no key. The sealed panel {'passed' if grade['status'] == 'PASS' else 'missed its target' }.")
    elif rstar:
        outcome = (f" The opened bracket supported {rstar} supplied letters. The sealed panel has "
                   f"{6 - len(pending)}/6 pushed decisions and awaits session two.")
    else:
        outcome = " No rung passed both plants and a full keyless shuffle, so the sealed panel was skipped."
    benchmark = rstar if grade and grade["status"] == "PASS" else 840
    lines = ["# 83-card practice bracket below 840 supplied letters", "", f"**{intro}{outcome}**", "",
        f"The sealed 83-card benchmark is **{benchmark} supplied letters**. The awake clock started at {clock()['start_utc']}. "
        f"The frozen files, native build, known key, zero-tolerance archived witness and footprint controls passed. [Checks]({LINK}STAGE0.json)", "",
        "The English and Finnish practice puzzles used the same plaintexts and keys across rungs. We scaled the 840-letter prefix allocation and kept the frozen work schedule and the 1,500 CPU-second reader. A plant qualified at 1,007 of 1,027 matching letters with exact legal replay of all nine messages. The pre-read counts show hidden positions reached before the reader. [Protocol and sources]"
        f"({LINK}BRACKET_PROTOCOL.json)", "",
        "| Rung and case | Correct letters | Proposal CPU s | Read CPU s | Hidden pre-read | Miss split |",
        "| --- | ---: | ---: | ---: | ---: | --- |"]
    for row in opened_rows:
        count = row["case"][-3:]
        label = f"{count} {row['case'][5:7].upper()}"
        correct = score(row)
        value = (f"{correct:,}/1,027" if correct is not None else
                 "Stage cutoff" if row["status"].startswith("STAGE_LIMIT") else "No key")
        proposal, reader = bracket_costs(row)
        lines.append(f"| {label} | {value} | {proposal} | {reader} | {pre(row)} | {miss(row)} |")
    for row in opened_rows:
        oracle = row.get("grade", {}).get("oracle", {})
        ranks = []
        for item in oracle.get("rows", []):
            rank = (f"menu rank {item['stored_rank']}" if item["stored_rank"] is not None else
                    f"absent, native rank {item['v4_native_rank']:,}")
            ranks.append(f"row {item['letter']} ({rank})")
        if ranks:
            tag = row["case"]
            lines += ["", f"{tag[5:7].upper()} at {tag[-3:]} letters had {', '.join(ranks)}."]
    null = bracket["shuffle"]
    if null:
        if "grade" in null:
            verdict = "yielded no key" if null["grade"]["keyless"] else "returned a legal key"
            lines += ["", f"The {bracket['lowest_opened_pair_read']}-letter English shuffle {verdict} in "
                      f"{decimal(null['cpu_seconds'])} CPU seconds. Its hidden pre-read was {pre(null)}. "
                      f"The proposal reused exact matching input. [Bracket and move-menu ranks]({LINK}BRACKET.json)"]
        else:
            lines += ["", f"The reader did not finish the matched shuffle before the bracket cutoff. [Bracket]({LINK}BRACKET.json)"]
    else:
        lines += ["", f"The matched shuffle required a rung where both plants read. [Bracket and move-menu ranks]({LINK}BRACKET.json)"]
    if not rstar:
        first_miss = next((row for row in opened_rows if not row.get('grade', {}).get('qualifies')), None)
        if first_miss:
            detail = first_miss.get("grade", {}).get("oracle")
            tag = first_miss["case"]
            label = f"{tag[5:7].upper()} at {tag[-3:]} letters"
            if detail and detail["absent_rows"]:
                failure = f"the selected menu was already missing {detail['absent_rows']} planted move rows"
            elif detail and detail["wrong_reset_names"]:
                failure = f"the selected proposal already had {detail['wrong_reset_names']} wrong reset names"
            elif first_miss["status"].startswith("STAGE_LIMIT"):
                failure = "the awake cutoff arrived before a full search decision"
            elif first_miss["status"] in {"TIME_CAP", "MEMORY_CAP"}:
                failure = "the reader hit its budget with the planted rows present and the reset names correct"
            else:
                failure = "the reader failed to return a key at the accuracy target"
            lines += ["", f"The first miss was {label}. In that case, {failure}."]
    if rstar:
        lines += ["", "| Sealed case | Decision / correct letters | Proposal CPU s | Read CPU s | Hidden pre-read | Miss split |",
                  "| --- | --- | ---: | ---: | ---: | --- |"]
        for tag in ORDER:
            row = grade["cases"][tag] if grade else read(OUT / f"DECISION_{tag}.json")
            if row is None:
                selected = stage.get("pending_selected", {}).get(tag)
                proposal = decimal(read(checked(selected))["cpu_seconds"]) if selected else "—"
                status = "Proposal saved, reader pending" if selected else "Pending"
                lines.append(f"| {tag} | {status} | {proposal} | — | — | — |")
                continue
            correct = score(row)
            result = f"{correct:,}/1,027" if correct is not None else row["status"].lower().replace("_", " ")
            if tag in MATCH and not row["witness"]:
                result = "Keyless" if row["cpu_seconds"] >= 1499.95 or row["status"] == "PROVED_KEYLESS" else "Keyless before full cap"
            lines.append(f"| {tag} | {result} | {decimal(row['proposal_cpu_seconds'])} | "
                         f"{decimal(row['cpu_seconds'])} | {pre(row)} | {miss(row)} |")
        if grade:
            lines += ["", f"The 30-position pre-read cutoff was report-only. Every qualifying difference was certified by exact legal replay of all nine messages. [Grade]({LINK}GRADE.json)"]
        else:
            protocol = read(OUT / "SEALED_PROTOCOL.json")
            window = protocol["reader_admission_awake_s"] + protocol["reserve_awake_s"]
            lines += ["", f"{stage['pending_reason']}. The checkpoint had {stage['remaining_awake_seconds']:,.0f} awake seconds left against the {window:,}-second reader window and closeout reserve. The four answers remain locked. [Session checkpoint]({LINK}STAGE2.json)"]
    lines += ["", f"Kept {storage['retained_bytes'] / (1 << 20):,.1f} MiB locally, including packets, decisions, miss proposals and witnesses for replay. The 1739 and 1737 archives stayed in place. All puzzle work used synthetic packets. [Retention]({LINK}RETENTION.json)",
              "", f"NEXT: {next_task}", ""]
    REPORT.write_text("\n".join(lines))
    return benchmark, readable


def fold(benchmark, readable, bracket, grade, stage, next_task):
    old = LEDGER.read_text()
    begin, end = "<!-- BEGIN_1749 -->", "<!-- END_1749 -->"
    if begin in old:
        before, _, body = old.partition(begin)
        _, _, after = body.partition(end)
        old = (before + after).lstrip()
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    blocks = []
    for path in pending:
        spec = pin(path)
        if f"{spec['path']} {spec['sha256']} -->" not in old:
            blocks.append(f"<!-- FOLDED1749 {spec['path']} {spec['sha256']} -->\n" +
                          path.read_text().strip().replace("](../", "]("))
        path.unlink()
    outcomes = ", ".join(f"{count} with {sum(bool(r.get('grade', {}).get('qualifies')) for r in bracket['rungs'][str(count)]['cases'].values())}/2 reads"
                         for count in bracket["rung_order"])
    sealed = (f"{grade['qualified']}/4 plants and {grade['keyless']}/2 keyless shuffles at {bracket['r_star']} letters"
              if grade else f"{6-len(stage['pending'])}/6 pushed decisions with answers locked" if stage.get("pending")
              else "Skipped because there was no qualifying bracket rung")
    rstar = bracket["r_star"] or "unestablished"
    lines = [begin, "## Daily summary — November 25, 2026, step 1749", "",
        "We gave the solver fewer clues from two practice puzzles made from English and Finnish books.",
        f"The tested clue counts were {outcomes}.",
        "Readable text appeared in the practice puzzles." if readable else "No opened practice puzzle reached the reading target.",
        (f"The sealed trial had {grade['qualified']} of four puzzles reach the reading target and {grade['keyless']} silent shuffles."
         if grade else f"We saved {6-len(stage['pending'])} sealed decisions for grading once all six are ready."
         if stage.get("pending") else "The opened trial did not qualify for a new sealed test."),
        f"The sealed practice benchmark stands at {benchmark} supplied letters.", "",
        "## Step 1749 · 83-card practice bracket below 840 letters", "",
        "| Tier 1 ID | Hypothesis and test | Result | Evidence |", "| --- | --- | --- | --- |",
        f"| 1749-BRACKET83 | Frozen v4w can read both languages at fewer than 840 supplied letters against a matched shuffle. | UNCLEAR | {outcomes}. Supported rung {rstar}. |",
        f"| 1749-SEALED83 | Frozen 2+2 practice panel with full matched controls at the opened rung. | UNCLEAR | {sealed}. |",
        f"| 1749-TRACKED | L1249, 83 cards, floor readers, synthetic Eye geometry, reset names and rows unknown. | {benchmark} supplied letters | Frozen 19-start v4w, 1,500 CPU s read. [Tracked row]({LINK}TRACKED_ROW.json) |",
        "", "[Report](BRACKET83_20261125.md)", "", f"NEXT: {next_task}", end, ""]
    LEDGER.write_text("\n".join(lines) + "\n" + "\n\n".join([*blocks, old.rstrip()]) + "\n")
    return pending


def close():
    session = 2 if (OUT / "SESSION2_STAGE2.json").exists() else 1
    assert awake() < deadline(session)
    git("pull", "--rebase", "origin", "main")
    bracket = read(OUT / "BRACKET.json")
    stage_file = OUT / ("STAGE2.json" if session == 1 else "SESSION2_STAGE2.json")
    stage = read(stage_file)
    grade = read(OUT / "GRADE.json")
    pending = stage.get("pending", [])
    answers_locked = None
    if bracket["r_star"] is not None:
        intake = read(OUT / "SEALED_INPUTS.json")
        frozen.lock_check(intake["answer_commitments"] | {"seeds": intake["private_seed_commitment"]})
        answers_locked = True
        for tag, commit in stage["decision_commits"].items():
            path = OUT / f"DECISION_{tag}.json"
            assert confirm_pushed(path) == commit and read(path)["evaluator_answer_reopens"] == 0
        if pending:
            assert not grade and tuple(pending) == ORDER[len(stage["decision_commits"]):]
    next_task = next_step(bracket, grade, pending)
    storage = retained(bracket, grade, pending, session)
    benchmark, readable = report(bracket, grade, stage, storage, next_task)
    checkpoint("TRACKED_ROW", session, status="UPDATED" if benchmark < 840 else "UNCHANGED",
               model="L1249", cards=83, floor_readers=True, geometry="Synthetic Eye geometry", hidden_key=True,
               sealed_supplied_letters=benchmark, prior_sealed_supplied_letters=840, r_star=bracket["r_star"],
               qualification=grade["qualified"] if grade else None, keyless=grade["keyless"] if grade else None,
               read_cpu_limit=1500, work="Frozen 19-start v4w work counts", actual_eye_input=False)
    deletions = fold(benchmark, readable, bracket, grade, stage, next_task)
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], check=True, timeout=120)
    subprocess.run(["node", "tests/test_research_map.cjs"], check=True, timeout=90)
    checkpoint("CLOSEOUT", session, status="GRADED" if grade else "HANDOFF" if pending else "NO_R_STAR",
               next=next_task, folded=[str(path.relative_to(ROOT)) for path in deletions], map_tests="PASS",
               bracket=pin(OUT / "BRACKET.json"), stage=pin(stage_file),
               grade=pin(OUT / "GRADE.json") if grade else None, answers_locked=answers_locked,
               retention=pin(OUT / "RETENTION.json"))
    paths = [REPORT, LEDGER, ROOT / ".gitignore", ROOT / "research-map.html", *deletions,
             OUT / "RETENTION.json", OUT / "TRACKED_ROW.json", OUT / "CLOSEOUT.json", stage_file,
             Path(__file__).resolve(), Path(__file__).with_name("s83_1749_reproduce.py").resolve()]
    if not bracket["r_star"]:
        paths.append(Path(__file__).with_name("s83_1749_sealed.py").resolve())
    git("add", "-A", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=45)
    git("commit", "-m", "Report the 83-card puzzle bracket and sealed-panel outcome")
    for _ in range(5):
        sent = git("push", "origin", "main", check=False)
        print(sent.stderr.decode().strip(), flush=True)
        if sent.returncode == 0:
            break
        git("pull", "--rebase", "origin", "main")
    else:
        raise RuntimeError("Could not push lane 1 closeout")
    print("Closeout commit", confirm_pushed(REPORT), flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
