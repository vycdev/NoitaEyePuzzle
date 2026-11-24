"""Write compact receipts, fold staged ledger rows and publish the closeout."""
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, pin, read
from s83_1739_checks import OUT, WORK, checkpoint
from s83_1739_panel import INTAKE, MATCH, ORDER, PLANTS, RULE, session_deadline
from se1731_panel import checked, confirm_pushed, git

REPORT = ROOT / "notes/SEALED83_840_20261124.md"
LEDGER = ROOT / "notes/IDEAS.md"
LINK = "../results/sealed83_840_1739_20261124/"


def fmt(value, decimals=2):
    return f"{value:,.{decimals}f}" if value is not None else "—"


def snapshot():
    grade = read(OUT / "GRADE.json")
    decisions = {}
    for tag in ORDER:
        path = OUT / f"DECISION_{tag}.json"
        if path.exists():
            confirm_pushed(path)
            decisions[tag] = read(path)
    return grade, decisions


def report(grade, decisions, summary):
    stage = read(OUT / "STAGE1.json")
    rule = read(RULE)
    tests = stage["comparisons"]
    count = sum(row["passes"] for row in tests.values())
    selections = stage["selections"]
    selected = sum(row["passes"] for row in selections.values())
    faster = f"{stage['speedup']:.2f}×" if stage["speedup"] else "unmeasured"
    native = rule["reuse"]["enabled"]
    link = lambda name, label: f"[{label}]({LINK}{name}.json)"
    if grade:
        passed = grade["status"] == "PASS"
        readable = [tag.upper() for tag in PLANTS if grade["cases"][tag]["rating"]["qualifies"]]
        opening = (f"Readable synthetic text appeared in {', '.join(readable)}. " if readable
                   else "No plant reached the reading target. ")
        opening += f"{grade['qualified']}/4 plants qualified and {grade['keyless']}/2 shuffles yielded no key. "
        opening += ("The sealed 83-card benchmark fell from 900 to 840 supplied letters." if passed
                    else "The sealed 83-card benchmark stays at 900 supplied letters.")
        next_task = ("Run a fresh sealed 83-card 810-letter panel under the same work counts." if passed
                     else "Test an answer-free row initializer on fresh synthetic 840-letter puzzles using the miss split.")
    else:
        certified = [tag.upper() for tag in PLANTS if decisions.get(tag, {}).get("witness")]
        opening = f"Certified synthetic text appeared in {', '.join(certified)}. " if certified else ""
        opening += f"The 840-letter panel reached {len(decisions)}/6 pushed decisions before the session cutoff. "
        opening += "The remaining cases and the grade carry over under the pushed protocol."
        next_task = "Resume the first unresolved 840-letter case from the pushed protocol, then grade the six decisions."
    lines = [
        "# Sealed 83-card puzzle at 840 supplied letters", "", f"**{opening}**", "",
        f"The known key and the step 1737 witness each replayed all 1,027 positions across nine messages. "
        f"The archived native build reproduced byte for byte and the 5 GiB footprint checks passed. "
        f"{link('STAGE0', 'Prechecks')}", "",
        f"The work-count proposer matched {count}/{len(tests)} archived comparisons and {selected}/3 previously "
        f"selected 840-letter proposals. Exact comparisons excluded elapsed-time fields only. "
        f"Its measured proposal speed was {faster} on the paired comparisons. "
        f"The four-hour run used {'the native work schedule and exact-input shuffle reuse' if native else 'stock v4 with its original CPU limits'}. "
        f"{link('STAGE1', 'Identity checks')} · {link('V4W_FREEZE', 'Frozen work counts and forecast')}", "",
        "The held-out books were *Three Men in a Boat*, *The Warden*, *Lastuja I–III* and "
        "*Välskärin kertomuksia 1*. Each shuffle reader used its own full packet. "
        "The pre-read cutoff of 30 hidden positions was report-only. "
        f"{link('SEALED_INPUTS', 'Packet and answer commitments')}", "",
        "| Case | Letters correct | Proposal CPU s | Read CPU s | Hidden pre-read | Result |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ]
    misses = []
    for tag in ORDER:
        row = decisions.get(tag)
        if row is None:
            lines.append(f"| {tag} | — | — | — | — | Pending |")
            continue
        item = grade["cases"][tag] if grade else {}
        correct = f"{item['correct']:,}/1,027" if item.get("correct") is not None else "—"
        preread = row["pre_read"]["hidden_positions"]
        result = ("Qualified" if item.get("rating", {}).get("qualifies") else
                  "Keyless" if tag in MATCH and row["witness"] is None else
                  row["status"].lower().replace("_", " ").capitalize())
        reuse = f" (from {row['proposal_reused_from']})" if row["proposal_reused_from"] else ""
        lines.append(f"| {tag} | {correct} | {fmt(row['proposal_cpu_seconds'])}{reuse} | "
                     f"{fmt(row['cpu_seconds'])} | {preread}/187 | {result} |")
        if "oracle" in item:
            miss = item["oracle"]
            ranks = ", ".join(f"{'ABCDEFGHIJKLMNOPQRSTUVWXYZ '[r['letter']]} {r['v4_rank']:,}"
                              + (" outside stored menu" if not r["in_menu"] else "")
                              for r in miss["rows"])
            misses.append(f"{tag.upper()} had {miss['wrong_reset_names']} wrong reset names and "
                          f"{miss['wrong_used_rows']}/{miss['total_used_rows']} wrong used rows. "
                          f"Planted row ranks were {ranks or 'unneeded'}.")
    if misses:
        lines.extend(["", *misses])
    if grade:
        proposal_cpu = sum(row["proposal_cpu_seconds"] for row in decisions.values())
        read_cpu = sum(row["cpu_seconds"] for row in decisions.values())
        residuals = sum(len(grade["cases"][tag]["rating"].get("residuals", [])) for tag in PLANTS)
        lines.extend(["", f"The panel used {fmt(proposal_cpu)} proposal and {fmt(read_cpu)} reading CPU seconds. "
                      f"Independent replay certified all nine messages for each recovered key, including "
                      f"{residuals} residual letter differences in total. {link('GRADE', 'Grade and row ranks')}"])
    else:
        lines.extend(["", f"Answers stayed locked. {link('STAGE2', 'Decision commits and handoff')}"])
    lines.extend(["", "Initial discovery included a filename-only listing under results. "
                  "Subsequent archive reads used named study receipts. All cipher work used synthetic data."])
    lines.extend(["", f"Kept {summary['retained_bytes'] / (1 << 20):,.1f} MiB of this step’s local files, "
                  f"including sealed packets, locked evaluator files, proposed rows and any legal witnesses. "
                  f"The step 1737 archive remains available for byte-level replay. {link('RETENTION', 'Retention receipt')}",
                  "", f"NEXT: {next_task}", ""])
    REPORT.write_text("\n".join(lines))
    return next_task, count, selected, faster


def retention():
    # The only pruning here is a size-triggered cleanup of this study's logs.
    # Keep every selected proposal, weight bank, packet and potential witness.
    def size():
        return sum(p.stat().st_size for p in WORK.rglob("*") if p.is_file())

    before = size()
    deleted = []
    if before > 1 << 30:
        logs = [p for part in ("calibration", "workers") for p in (WORK / part).glob("*.log")]
        for path in sorted(logs, key=lambda p: p.stat().st_size, reverse=True):
            if size() <= 1 << 30:
                break
            deleted.append(pin(path))
            path.unlink()
    return checkpoint("RETENTION", status="RECORDED", original_bytes=before, retained_bytes=size(),
                      removed_logs=deleted, kept=["work-count code", "sealed packets and roots",
                          "locked evaluator and regeneration seeds", "decisions", "all proposals and weights",
                          "witnesses", "step 1737 archive"],
                      regeneration="After the pushed grade, run the venv Python with "
                                   "-B scripts/s83_1739_panel.py regenerate using the sealed private seed file.")


def ledger(grade, decisions, counts, selected, faster):
    old = LEDGER.read_text()
    pending = sorted(LEDGER.parent.glob("pending/*_IDEAS_ROWS.md"))
    blocks = []
    for path in pending:
        spec = pin(path)
        marker = f"<!-- FOLDED1739 {spec['path']} {spec['sha256']} -->"
        if marker not in old:
            blocks.append(marker + "\n" + path.read_text().strip().replace("](../", "]("))
        path.unlink()
    qualified = grade["qualified"] if grade else None
    keyless = grade["keyless"] if grade else sum(t in MATCH and not r["witness"] for t, r in decisions.items())
    qualified_sentence = (f"{qualified} of four practice puzzles reached the reading target." if grade else
                          f"{len(decisions)} of six decisions were saved and the answers remain sealed.")
    readable_sentence = ("Readable text appeared in the practice puzzles." if qualified or
                         any(row["witness"] for row in decisions.values()) else
                         "The completed trials yielded no certified text.")
    next_sentence = ("The next trial can supply fewer letters." if grade and grade["status"] == "PASS" else
                     "The next trial can check why the missed puzzles were hard to read." if grade else
                     "The next session will finish the remaining trials before checking the answers.")
    intro = [
        "## Daily summary — November 24, 2026 UTC, step 1739", "",
        "We tested a faster way to propose keys for the eighty-three-card practice puzzle.",
        "Four book-based puzzles each supplied 840 letters, and two shuffled copies checked for false readings.",
        qualified_sentence, readable_sentence, next_sentence, "",
        "## Step 1739 · Sealed 83-card practice at 840 supplied letters", "",
        "| Tier 1 ID | Hypothesis and test | Result | Evidence |",
        "| --- | --- | --- | --- |",
        f"| 1739-V4W | Compare deterministic proposal work on archived starts and opened cases. | UNCLEAR | "
        f"{counts} archived comparisons matched, {selected}/3 selected proposals matched and measured speed was {faster}. |",
        f"| 1739-SEALED83-840 | Read four fresh synthetic practice puzzles and two matched shuffles. | UNCLEAR | "
        f"{f'{qualified}/4 qualified and {keyless}/2 keyless shuffles' if grade else f'{len(decisions)}/6 decisions pushed'} at 840 letters. |",
        f"| 1739-PREREAD-ORACLE | Check report-only hidden-prefix counts and separate reset-name misses from planted-row ranks. | UNCLEAR | "
        + " ".join(f"{t} {r['pre_read']['hidden_positions']}/187." for t, r in decisions.items()) + " |",
        "", "[Report](SEALED83_840_20261124.md)", "",
    ]
    if old.startswith(intro[0]):
        # An authorized session 2 replaces this step's summary and rows.
        end = old.index("[Report](SEALED83_840_20261124.md)") + len("[Report](SEALED83_840_20261124.md)")
        old = old[end:].lstrip()
    LEDGER.write_text("\n".join(intro) + "\n" + "\n\n".join([*blocks, old.rstrip()]) + "\n")
    return pending


def close():
    session = 2 if (OUT / "SESSION2_STAGE2.json").exists() else 1
    assert awake() < session_deadline(session)
    git("pull", "--rebase", "origin", "main")
    grade, decisions = snapshot()
    summary = retention()
    next_task, count, selected, faster = report(grade, decisions, summary)
    deletions = ledger(grade, decisions, count, selected, faster)
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], check=True, timeout=120)
    subprocess.run(["node", "tests/test_research_map.cjs"], check=True, timeout=90)
    workers = [trial["timing"] for row in decisions.values() for trial in row["trials"].values()]
    assert all(row["reaped"] for row in workers)
    checkpoint("CLOSEOUT", status="GRADED" if grade else "HANDOFF", session=session,
               next=next_task, panel=pin(OUT / "GRADE.json") if grade else pin(OUT / "STAGE2.json"),
               decision_count=len(decisions), map_tests="PASS", retention=pin(OUT / "RETENTION.json"),
               folded=[str(p.relative_to(ROOT)) for p in deletions], all_reader_children_reaped=True)
    paths = [LEDGER, REPORT, ROOT / "research-map.html", OUT / "CLOSEOUT.json", OUT / "RETENTION.json", *deletions]
    git("add", "-A", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=45)
    git("commit", "-m", "Report the sealed 83-card 840-letter puzzle panel")
    for _ in range(5):
        result = git("push", "origin", "main", check=False)
        print(result.stderr.decode().strip(), flush=True)
        if result.returncode == 0:
            break
        git("pull", "--rebase", "origin", "main")
    else:
        raise RuntimeError("Could not push closeout after five attempts")
    for path in paths:
        if path.exists():
            confirm_pushed(path)
        else:
            assert git("cat-file", "-e", f"origin/main:{path.relative_to(ROOT)}",
                       check=False).returncode != 0
    print("Closeout commit", confirm_pushed(REPORT), flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
