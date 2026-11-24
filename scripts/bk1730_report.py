"""Close out the sealed practice session and hand its Tier 1 row to lane 1."""

from datetime import datetime
from shlex import join
import sys

import bk1726_runtime as rt
from bk1726_sealed import ORDER, locked, path
from bk1730_preflight import FREEZE, INPUTS, PREFLIGHT, START
from fl1714_develop import cpu_seconds
import ld1719_runtime as frozen

NOTE = rt.ROOT / "notes/SEALED43_720_20261124.md"
PENDING = rt.ROOT / "notes/pending/step1730_IDEAS_ROWS.md"
TIERS = dict(TIME_CAP="capped", EXHAUSTED="exhausted", PROVED_KEYLESS="proved keyless",
             LEGAL_KEY="legal key", NO_KEY="no key")


def retention(seal, graded):
    items = [file for file in rt.WORK.rglob("*") if file.is_file() and not file.is_symlink()]
    sizes = {file: file.stat().st_size for file in items}
    before = sum(sizes.values())
    kept = before
    deleted = []
    if graded and kept > rt.GIB:
        successful = [seal["tags"][label] for label, row in graded["grades"].items() if row["qualifying"]]
        paths = []
        for tag in successful:
            case = rt.read(path(tag))["case"]
            selected = {rt.ROOT / case[k]["proposal"]["path"]
                        for k in ("selection", "original_selection") if k in case}
            paths.extend(file for file in rt.RUNS.glob(f"bk1726_{tag}.start-*.npz")
                         if file.with_suffix(".json") not in selected)
        for file in sorted(paths, key=sizes.__getitem__, reverse=True):
            if kept <= rt.GIB:
                break
            deleted.append(rt.pin(file))
            file.unlink()
            kept -= sizes[file]

    start = datetime.fromisoformat(rt.read(START)["start_utc"])
    all_timings = [rt.read(file) for file in rt.TMP.glob("*.timing.json")]
    session_timings = sorted((row for row in all_timings
                              if datetime.fromisoformat(row["launched_utc"]) >= start),
                             key=lambda row: row["launched_utc"])
    panel_timings = [row for row in all_timings if row["label"].startswith("sealed-")
                     and "-720" in row["label"] and "-oracle-" not in row["label"]
                     and not row["label"].endswith("-comparison")]
    return rt.checkpoint(
        "SESSION2_RETENTION", status="COMPLETE", before_bytes=before, kept_bytes=kept,
        kept_for="Evaluation and replay" if graded else "Session 3 continuation and later evaluation",
        removed=deleted, session_worker_cpu_seconds=cpu_seconds(session_timings),
        panel_worker_cpu_seconds=cpu_seconds(panel_timings), worker_launches=len(session_timings),
        peak_worker_rss_bytes=max((row["peak_rss_bytes"] for row in session_timings), default=0),
        worker_peaks=[{k: row[k] for k in ("label", "pid", "launched_utc", "cpu_seconds",
                                          "peak_rss_bytes", "peak_sampled_threads")}
                      for row in session_timings])


def scaling(graded):
    remaining = frozen.hard_end() - rt.awake()
    if remaining < 1800:
        return rt.checkpoint("STAGE3_S2", status="DEFERRED", reason="Fewer than 30 awake minutes remain.",
                             available_awake_seconds=round(remaining, 3))
    rt.checkpoint("STAGE3_S2_START", status="RUNNING", available_awake_seconds=round(remaining, 3),
                  free_bytes=rt.free_disk())
    opened = {label: rt.read(path(f"opened-{label}-600")) for label in ("en0", "fi0")}
    diagnostic = rt.read(path("STAGE1"))["oracle"]["opened-en0-600"]
    panel_status = graded["status"] if graded else "UNGRADED"
    rungs = {37: 750, 43: 720 if panel_status == "PASS_PRACTICE" else 840, 57: 899, 83: 960}
    return rt.checkpoint("STAGE3_S2", status="COMPLETE", decks=rungs, sealed_720=panel_status,
                         opened_600={label: dict(correct=row["grade"]["correct"], route=row["route"],
                                                 metrics=row["metrics"], blocker=row["blocker"])
                                     for label, row in opened.items()},
                         opened_600_en0_oracle={name: diagnostic[name] for name in ("rows", "names")})


def readout(arm):
    for field in ("grade", "repair_grade"):
        grade = arm.get(field, {})
        if grade.get("correct") is not None:
            return f"{grade['correct']:,}/1,027 via {grade['route']}"
    status = [arm.get("status", "unrun"), arm.get("repair", {}).get("status")]
    return ", ".join(TIERS.get(x, x.lower().replace("_", " ")) for x in status if x)


def miss_row(label, row):
    data = row.get("comparison") or row
    if "wrong_names" not in data:
        return f"| {label.upper()} | — | — | — | — | — |"
    used = data["wrong_used_rows"]
    missing = [x for x in used if data["planted_final_top128_ranks"][x] is None]
    return (f"| {label.upper()} | {len(data['wrong_names'])} | {len(used)} | {len(missing)} | "
            f"{readout(row.get('rows', {}))} | {readout(row.get('names', {}))} |")


def report(seal, graded, oracle, scale, keep):
    count = len(seal["finished"])
    if graded:
        readable = graded["qualifying"] > 0
        title = ("Readable synthetic practice text appeared. " if readable else
                 "No qualifying synthetic practice text appeared. ")
        title += (f"The 720-letter panel {'passed' if graded['status'] == 'PASS_PRACTICE' else 'did not pass'} "
                  f"with {graded['qualifying']}/4 qualifying plants.")
        status = f"{graded['qualifying']}/4 plants qualified and {len(graded['shuffles']['legal_key'])}/2 shuffles yielded a legal key."
        next_task = ("Test planted move-row candidate coverage on fresh 43-card practice pairs at 600 letters."
                     if not oracle.get("diagnoses") else
                     "Test candidate coverage on fresh 43-card pairs using the missed rows identified by the oracle.")
    else:
        title = f"The sealed 720-letter panel remains ungraded with {count}/6 decisions pushed."
        status = f"{count}/6 decisions pushed. The sealed panel awaits a grade."
        next_task = ("Resume the published 720-letter panel on lane 2 in the fixed order with the frozen allocations."
                     if seal["remaining"] else
                     "Verify all six published decisions and finish grading the sealed 720-letter panel on lane 2.")

    preflight = rt.read(PREFLIGHT)
    rows = ["# Sealed 43-card practice at 720 supplied letters · Session 2", "", f"**{title}**", "",
            f"Started {rt.read(START)['start_utc']} with a 14,400-second awake limit and a 1,500-second reserve. "
            "This panel used 1,027-letter synthetic puzzle messages with 307 letters hidden. It carries zero owner-gate credit."]
    if preflight["status"] == "PASS":
        rows.extend(["", "The published freeze, six packet/root pairs and EN0 checkpoint matched. "
                     "The known-key round trip and exact 1724 witness replay passed. The unchanged five-GiB "
                     "guard caught the oversized allocation. Mode, effective access and file timestamps were "
                     "consistent with the evaluator staying locked since session 1. The first precheck parser "
                     "misread the intake tag list and was corrected before any worker ran."])
    else:
        rows.extend(["", f"The preflight stopped on {preflight['reason']}."])
    if count:
        rows.extend(["", "| Case | Decision | Route | CPU s | Correct / 1,027 | Commit |",
                     "| --- | --- | --- | ---: | ---: | --- |"])
        decisions = {}
        for label in ORDER:
            if label not in seal["finished"]:
                continue
            row = rt.read(path(seal["tags"][label]))
            decisions[label] = row
            grade = graded["grades"].get(label, {}) if graded else {}
            correct = grade.get("correct")
            rows.append(f"| {label.upper()} | {TIERS[row['status']]} | {row['route']} | "
                        f"{row['cpu_seconds']:,.1f} | {correct if correct is not None else '—'} | "
                        f"`{seal['finished'][label][:12]}` |")
        en0 = decisions["en0"]["case"]
        handoff = en0["selection"].get("handoff", {})
        if handoff.get("status") == "IMPROVED":
            repeat = en0["v2"]
            routes = []
            for name, field in (("engine", "primary"), ("repair", "repair")):
                if field in repeat:
                    result = repeat[field]["status"]
                    routes.append(f"{name} {TIERS.get(result, result.lower().replace('_', ' '))}")
            rows.extend(["", f"EN0's first repair used its full 2,400-second allocation. The reranker "
                         f"raised supplied-letter replay from {handoff['before']} to {handoff['after']}/720. "
                         f"On the retry, {' and '.join(routes)}."])
        if not graded and all(row["status"] != "LEGAL_KEY" for row in decisions.values()):
            rows.extend(["", "The completed searches yielded no readable replay."])
    rows.extend(["", f"Search workers used {keep['panel_worker_cpu_seconds']:,.1f} CPU s across both sessions, "
                 f"including session 1's EN0 starts and engine. All session 2 workers used "
                 f"{keep['session_worker_cpu_seconds']:,.1f} CPU s. "
                 f"Peak session 2 worker RSS was {keep['peak_worker_rss_bytes']/rt.GIB:.2f} GiB."])
    repair = rt.read(path("STAGE1_S2_PLUMBING"))
    if repair:
        rows.extend(["", "The receipt writer passed the case label twice and stopped after EN0 finished. "
                     f"The publication-only restart cost {repair['charged_case_awake_seconds_since_worker']:.1f} "
                     "awake seconds charged to EN0. It used the saved result and reran zero workers. "
                     "The checkpoint links to the corrected continuation command."])
    if seal["remaining"]:
        pending = ", ".join(label.upper() for label in seal["remaining"])
        rows.extend(["", f"{seal['reason']} Pending in fixed order are {pending}. The evaluator stayed locked "
                     "and no readability verdict or oracle grade was made."])
    if graded:
        rows.extend(["", "Each qualifying key replayed all nine messages in both directions. "
                     "Each shuffle received the frozen 480-second allocation. A cap leaves keylessness unresolved."])
    if oracle.get("diagnoses"):
        rows.extend(["", "| Miss | Wrong reset names | Wrong used rows | Absent from selected top 128 | Planted rows | Planted names |",
                     "| --- | ---: | ---: | ---: | --- | --- |"])
        rows.extend(miss_row(label, row) for label, row in oracle["diagnoses"].items())
    if scale["status"] == "COMPLETE":
        rows.extend(["", "| Cards | Supplied letters |", "| ---: | ---: |",
                     *(f"| {cards} | {letters} |" for cards, letters in scale["decks"].items()),
                     ""])
        if not graded:
            rows.extend(["The sealed 43-card rung stays at 840 pending the 720 grade.", ""])
        rows.append("At 600 supplied letters, the initial English and Finnish candidates had all reset names right. "
                     "The selected lists missed three used English rows and two used Finnish rows, compared with "
                     "zero and one at 720. Two of the English rows and both Finnish rows were absent from every "
                     "completed start at 600. Finnish repair certified 1,024 letters. English had no bounded "
                     "witness before the deadline, while both the planted-row engine and the planted-name repair "
                     "read all 1,027 letters. This pair makes missing move rows a practical limit below 720, "
                     "even when reset names are already correct.")
    rows.extend(["", f"Kept {keep['kept_bytes']/2**20:,.1f} MiB for {keep['kept_for'].lower()}. "
                 f"Removed {len(keep['removed'])} bulk files.", "",
                 "[Session checkpoint](../results/bracket43_1726_20261124/SESSION2.json)", "",
                 f"NEXT: {next_task}"])
    NOTE.write_text("\n".join(rows) + "\n")
    ledger = ["# Step 1730 pending Tier 1 rows", "",
              "| ID | Hypothesis and expected observation | Test | Result |",
              "| --- | --- | --- | --- |",
              "| 1730-SEALED43 | 720 supplied letters recover at least three of four fresh 43-card practice "
              "plants with legal replay and silent shuffles. | Same-lane continuation of the frozen English and "
              f"Finnish 2+2 panel and two matched shuffles. | UNCLEAR for Eye evidence. {status} |", "",
              f"{title} The work used synthetic puzzle messages and grants zero Eye recovery credit.", "",
              "[Report](../SEALED43_720_20261124.md)"]
    PENDING.write_text("\n".join(ledger) + "\n")


def main():
    rt.setup(START)
    seal = rt.read(path("SESSION2"))
    graded = rt.read(path("STAGE2_S2_GRADE"))
    oracle = rt.read(path("STAGE2_S2_ORACLE")) or {}
    locked(rt.read(path("SEALED_INPUTS")))
    if seal["remaining"]:
        rt.checkpoint("STAGE2_S2_DEFERRED", status="EVALUATOR_LOCKED",
                      reason="Grading requires all six decisions to be pushed.", remaining=seal["remaining"])
        seal["resume"] = join([sys.executable, "-B", "scripts/bk1730_session.py", "resume", "3"])
        rt.write(path("SESSION2"), seal)
    scale = scaling(graded)
    keep = retention(seal, graded)
    report(seal, graded, oracle, scale, keep)
    inputs = [NOTE, PENDING, rt.ROOT / "scripts/bk1730_preflight.py",
              rt.ROOT / "scripts/bk1730_session.py", rt.ROOT / "scripts/bk1730_report.py",
              path("SESSION2"), path("STAGE3_S2"), path("SESSION2_RETENTION")]
    for name in ("STAGE2_S2_START", "STAGE2_S2_GRADE", "STAGE2_S2_ORACLE", "STAGE2_S2_DEFERRED",
                 "STAGE3_S2_START"):
        if path(name).exists():
            inputs.append(path(name))
    frozen.publish(inputs, "Report the sealed 720-letter practice panel session 2")


if __name__ == "__main__":
    main()
