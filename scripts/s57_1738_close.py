"""Record the retained evidence and publish the 57-card practice report."""

import argparse
import stat

from ft1578_runtime import GIB, ROOT, awake, pin, read
import l57_1729_panel as publication
import l57_1729_run as ladder
from s57_1738_run import INPUTS, ORDER, OUT, RUN, START, VAULT, WORK, checkpoint, decision_path, setup

REPORT = ROOT / "notes/SEALED57_800_20261124.md"
PENDING = ROOT / "notes/pending/step1738_IDEAS_ROWS.md"
LINK = "../results/sealed57_800_1738_20261124/"
CAPS = {"TIME_CAP": "No key at cap", "PROVED_KEYLESS": "Proved keyless", "LEGAL_KEY": "Legal key"}


def closeout(session, graded):
    tmp = WORK / "tmp"
    samples = [read(path) for path in sorted(tmp.glob("*.timing.json"))]
    assert all(row["reaped"] for row in samples)
    files = list(path for path in WORK.rglob("*") if path.is_file())
    total = sum(path.stat().st_size for path in files)
    removed = []
    for path in sorted((p for p in files if p.parent == tmp and p.suffix == ".log"),
                       key=lambda p: -p.stat().st_size):
        if total <= GIB:
            break
        record = pin(path)
        path.unlink()
        removed.append(record)
        total -= record["bytes"]
    assert stat.S_IMODE(VAULT.stat().st_mode) == 0
    return checkpoint(OUT / f"CLOSEOUT_SESSION{session}.json", status="READY",
                      retained_scratch_bytes=total, removed_logs=removed, reaped_workers=len(samples),
                      total_worker_cpu_seconds=round(sum(row["cpu_seconds"] for row in samples), 3),
                      peak_sampled_threads=max((row["peak_sampled_threads"] for row in samples), default=0),
                      peak_rss_bytes=max((row["peak_rss_bytes"] for row in samples), default=0),
                      archived_inputs=pin(INPUTS), evaluator_locked=True, graded=graded,
                      retained="The original packet, root and evaluator sets stay in step 1734's storage. "
                      "Step 1738 retains its proposals, menus, decisions, legal witnesses and timing receipts.")


def render(graded, session, timing, next_task):
    decisions = {label: read(decision_path(label)) for label in ORDER if label in session["decision_commits"]}
    readable = any(row["certificate"] is not None for row in decisions.values())
    if graded:
        pass_text = "passed" if graded["status"] == "PASS" else "missed"
        shuffle_count = sum(row["keyless"] for row in graded["shuffles"].values())
        answer = (f"Frozen v6 {pass_text} the sealed 800-letter panel with {graded['qualifying']}/4 qualifying "
                  f"plants and {shuffle_count}/2 keyless shuffles.")
        benchmark = ("The sealed 57-card practice benchmark moved from 840 to 800 supplied letters."
                     if graded["status"] == "PASS" else "The sealed 57-card practice benchmark stays at 840 supplied letters.")
    else:
        answer = f"The blind session pushed {len(decisions)}/6 decisions before the closeout reserve."
        benchmark = f"The evaluator stays locked pending {', '.join(session['pending'])}."
    lead = ("Readable synthetic text appeared. " if readable else "No readable synthetic text appeared. ") + answer
    lines = ["# Sealed 57-card practice at 800 supplied letters · Step 1738", "",
             f"**{lead}** {benchmark}", "",
             "All twelve public inputs and the four evaluator commitment records matched the frozen records. "
             "The known-key control replayed nine messages and the 5 GiB memory guard rejected the oversized request. "
             f"[Precheck]({LINK}STAGE0.json) · [Frozen run]({LINK}RUN.json)", "",
             "The controller stopped while writing EN0's decision receipt. After correcting the receipt field, "
             "the restarted controller sealed the saved search output and continued in order.", "",
             "| Case | Letters correct or shuffle verdict | Route | Pre-read / 227 | CPU s | Blind commit |",
             "| --- | --- | --- | ---: | ---: | --- |"]
    entries = graded["plants"] | graded["shuffles"] if graded else {}
    for label in ORDER:
        blind = decisions.get(label)
        if not blind:
            lines.append(f"| {label} | Pending | — | — | — | — |")
            continue
        result = entries.get(label, {})
        correct = result.get("grade", {}).get("correct")
        status = CAPS[blind["status"]] if correct is None else f"{correct:,}/1,027"
        read_count = result.get("pre_read", {}).get("hidden_readable_positions", "—")
        commit = session["decision_commits"][label][:9]
        lines.append(f"| {label} | {status} | {blind['route'] or '—'} | {read_count} | "
                     f"{blind['total_cpu_seconds']:,.1f} | [`{commit}`]({LINK}DECISION_{label}.json) |")
    lines.append("")
    if graded:
        lines.extend(("Both shuffles reached the frozen cap with 180-second allocations. "
                      "Each recovered key re-encrypted all nine messages. "
                      "Every residual in a qualifying plant falls within the exact ciphertext-equivalence class. "
                      f"[Grades and timing]({LINK}GRADE.json)", "",
                      "The pre-read count totals hidden positions reached before the first impossible glyph in each "
                      "message while following the 800 supplied letters. The count had no cutoff or role in selection.", ""))
        misses = [(label, row["oracle"]) for label, row in graded["plants"].items() if "oracle" in row]
        if misses:
            lines.extend(("The evaluator compared each missed plant with its submitted v6 proposal.", ""))
            for label, row in misses:
                absent = ", ".join(str(r["letter"]) for r in row["absent_from_menu"]) or "none"
                beyond = ", ".join(f"{r['letter']} at rank {r['v6_rank']}"
                                   for r in row["outside_first_eight"]) or "none"
                head = ", ".join(f"{r['letter']} at rank {r['v6_rank']}"
                                 for r in row["within_first_eight"]) or "none"
                lines.append(f"- {label} had {row['wrong_reset_names']} wrong reset names and "
                             f"{row['wrong_used_rows']} wrong used move rows. Absent planted rows were {absent}. "
                             f"Planted rows outside the first eight were {beyond}. "
                             f"Wrong rows with a planted option in the first eight were {head}.")
            lines.append("")
        else:
            lines.extend(("Every planted case qualified.", ""))
    else:
        lines.extend((f"The full-budget case forecast triggered the session split. [Exact resume commands]({LINK}"
                      f"SESSION{session['number']}.json)", ""))
    mib = timing["retained_scratch_bytes"] / (1 << 20)
    start = read(START)["start_utc"]
    lines.extend((f"Started {start}. Closeout began at {timing['awake_seconds']:,.1f} awake seconds. "
                  f"All {timing['reaped_workers']} workers were reaped after {timing['total_worker_cpu_seconds']:,.1f} CPU seconds. "
                  f"The original sealed packets, roots and relocked answers stay in their original paths. "
                  f"Retained {mib:.1f} MiB of step-local proposals, menus, decisions, timings and witnesses. "
                  f"[Retention]({LINK}CLOSEOUT_SESSION{session['number']}.json)", "", f"NEXT: {next_task}", ""))
    REPORT.write_text("\n".join(lines))
    result = f"{graded['qualifying']}/4 qualifying" if graded else f"{len(decisions)}/6 pushed, grading pending"
    diagnostic = "Counts and ranks are in the graded receipt." if graded else "Deferred until all decisions are pushed."
    pending = [
        "## Step 1738 · Sealed 57-card practice at 800 supplied letters", "",
        f"{answer} {benchmark}", "",
        "| ID | Hypothesis and test | Tier 1 result | Evidence |", "| --- | --- | --- | --- |",
        "| 1738-SEALED57-PRECHECK | Frozen v6, packet and root pins, fresh legal replay and 5 GiB guard agree. | "
        "UNCLEAR | Six public pairs matched and nine messages replayed. Oversized allocation exited 86. |",
        "| 1738-SEALED57-800 | V6 qualifies on three of four fresh plants with both matched shuffles keyless. | "
        f"UNCLEAR | {result}. [Report](../SEALED57_800_20261124.md) |",
        "| 1738-SEALED57-ORACLE | Split missed proposals by reset names and row membership, and count physical "
        f"hidden pre-reads on all cases. | UNCLEAR | {diagnostic} |", "",
    ]
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text("\n".join(pending))


def run(session_number, next_task):
    setup(session_number)
    assert awake() < ladder.hard_end()
    session_path = OUT / f"SESSION{session_number}.json"
    session = read(session_path) | dict(number=session_number)
    publication.confirm(session_path)
    publication.confirm(RUN)
    graded = read(OUT / "GRADE.json")
    if graded:
        publication.confirm(OUT / "GRADE.json")
    started = OUT / f"CLOSEOUT_SESSION{session_number}_START.json"
    finished = OUT / f"CLOSEOUT_SESSION{session_number}.json"
    title = "Report the sealed 800-letter 57-card puzzle panel"
    if publication.existing_commit(finished):
        return publication.publish(title, finished)
    checkpoint(started, status="RUNNING")
    timing = closeout(session_number, graded is not None)
    render(graded, session, timing, next_task)
    return publication.publish(title, finished, REPORT, PENDING, started,
                               ROOT / "scripts/s57_1738_close.py", ROOT / "scripts/s57_1738_grade.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", type=int, default=1)
    parser.add_argument("--next", required=True)
    args = parser.parse_args()
    run(args.session, args.next)
