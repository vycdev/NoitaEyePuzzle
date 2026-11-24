"""Write the session 3 puzzle report and its handoff to the ledger lane."""

from datetime import datetime
from shlex import join
import sys

import bk1726_runtime as rt
from bk1726_sealed import ORDER, locked, path
from bk1730_report import TIERS
from bk1733_session import HOLDOUTS, SHUFFLES
from fl1714_develop import cpu_seconds
import ld1719_runtime as frozen

NOTE = rt.ROOT / "notes/SEALED43_720_S3_20261124.md"
PENDING = rt.ROOT / "notes/pending/step1733_IDEAS_ROWS.md"
RUNG57 = rt.ROOT / "results/ladder57_840_1729_20261124/GRADE.json"
RUNG83 = rt.ROOT / "results/sealed83_900_1731_20261124/GRADE.json"


def reading(arm):
    rows = [arm.get(key, {}) for key in ("grade", "repair_grade")]
    return max((row for row in rows if row.get("correct") is not None),
               key=lambda row: row["correct"], default={})


def arm_summary(arm):
    grade = reading(arm)
    if grade:
        return f"{grade['correct']:,}/1,027 via {grade['route']}"
    codes = [arm.get("status"), arm.get("repair", {}).get("status", arm.get("repair_status"))]
    return " / ".join(TIERS.get(code, code.lower().replace("_", " ")) for code in codes if code) or "—"


def miss_description(label, diagnosis):
    final = diagnosis["menus"]["final"]
    return (f"{label.upper()} had {len(final['wrong_reset_names'])} wrong reset names, "
            f"{len(final['wrong_used_rows'])} wrong used rows and "
            f"{len(final['absent_from_selected_menu'])} planted used rows absent from its selected menu. "
            f"{len(final['absent_from_all_completed_starts_and_selected'])} were absent from every stored menu.")


def comparison(diagnoses, history):
    clauses = []
    for label, diagnosis in diagnoses.items():
        final = diagnosis["menus"]["final"]
        missing = len(final["absent_from_selected_menu"])
        absent = len(final["absent_from_all_completed_starts_and_selected"])
        rows = reading(diagnosis.get("rows", {})).get("qualifying")
        names = reading(diagnosis.get("names", {})).get("qualifying")
        case = label.upper()
        if absent and rows and not names:
            clauses.append(f"For {case}, {absent} used planted rows were missing from every saved menu, "
                           "and supplying the rows was the only probe to yield a qualifying read.")
            if not final["wrong_reset_names"] and final["supplied_hits"] == 720:
                clauses.append("The same candidate coverage gap occurred at 720 even with every reset name right "
                               "and full supplied-letter replay.")
        elif absent and rows and names:
            clauses.append(f"For {case}, {absent} used planted rows were missing from every saved menu, "
                           "and each planted-component probe independently yielded a qualifying read.")
        elif absent:
            clauses.append(f"For {case}, {absent} used planted rows were missing from every saved menu, "
                           "which blocked the stored menus from reproducing the planted key.")
        elif missing:
            clauses.append(f"For {case}, other saved starts contained each of the {missing} used planted rows "
                           "omitted by the selected menu.")
        else:
            clauses.append(f"For {case}, the selected menu already contained every used planted row.")
    counts = {lang: len(row["metrics"]["missing_from_all_completed_starts"])
              for lang, row in history["opened_600"].items()}
    return (f"At 600 supplied letters, {counts['en0']} English and {counts['fi0']} Finnish used planted rows "
            "were absent from every completed start. " + " ".join(clauses))


def scaling(grade, diagnoses):
    available = frozen.hard_end() - rt.awake()
    if available < 1800:
        return rt.checkpoint("STAGE3_S3", status="DEFERRED", reason="Fewer than 30 awake minutes remain.",
                             available_awake_seconds=round(available, 3))
    rt.checkpoint("STAGE3_S3_START", status="RUNNING", available_awake_seconds=round(available, 3),
                  free_bytes=rt.free_disk())
    grade57 = rt.read(RUNG57)
    assert grade57["status"] == "PASS" and grade57["qualifying"] == 3
    grade83 = rt.read(RUNG83)
    grade83_pushed = grade83 is not None and (
        frozen.git("show", f"origin/main:{RUNG83.relative_to(rt.ROOT)}", check=False).stdout == RUNG83.read_bytes())
    rung83 = 900 if grade83_pushed and grade83["status"] in ("PASS", "PASS_PRACTICE") else 960
    prior = rt.read(path("STAGE3_S2"))
    decks = {37: prior["decks"]["37"], 43: 720 if grade and grade["status"] == "PASS_PRACTICE" else 840,
             57: 840, 83: rung83}
    return rt.checkpoint("STAGE3_S3", status="COMPLETE", decks=decks, step1729=rt.pin(RUNG57),
                         step1731=rt.pin(RUNG83) if grade83_pushed else None,
                         comparison=(comparison(diagnoses, prior) if diagnoses else
                                     "The 720-letter miss comparison awaits the sealed oracle split."))


def retention(seal, grade):
    items = {file: file.stat().st_size for file in rt.WORK.rglob("*")
             if not file.is_symlink() and file.is_file()}
    before = kept = sum(items.values())
    removed = []
    if grade and kept > rt.GIB:
        candidates = []
        for label, result in grade["grades"].items():
            if not result["qualifying"] or int(rt.read(path(seal["tags"][label]))["session"]) != 3:
                continue
            tag = seal["tags"][label]
            case = rt.read(path(tag))["case"]
            selected = {frozen.at(case[field]["proposal"]) for field in ("selection", "original_selection")
                        if field in case}
            candidates.extend(file for file in rt.RUNS.glob(f"bk1726_{tag}.start-*.npz")
                              if file.with_suffix(".json") not in selected)
        for file in sorted(candidates, key=items.__getitem__, reverse=True):
            if kept <= rt.GIB:
                break
            removed.append(rt.pin(file))
            file.unlink()
            kept -= items[file]
    start = datetime.fromisoformat(rt.read(frozen.START)["start_utc"])
    all_timings = [rt.read(file) for file in rt.TMP.glob("*.timing.json")]
    session = sorted((row for row in all_timings if datetime.fromisoformat(row["launched_utc"]) >= start),
                     key=lambda row: row["launched_utc"])
    panel = [row for row in all_timings if row["label"].startswith("sealed-")
             and "-720" in row["label"] and "oracle-" not in row["label"]
             and not row["label"].endswith("-comparison")]
    kept_for = ("Continuation with the evaluator locked" if not grade else
                "Independent replay and follow-up on the missed proposals")
    if grade and seal["held_out"]:
        kept_for += ", including the sealed holdout packets and answers"
    panel_cpu = cpu_seconds(panel)
    if grade:
        assert panel_cpu == grade["panel_cpu_seconds"]
    return rt.checkpoint("SESSION3_RETENTION", status="COMPLETE", before_bytes=before, kept_bytes=kept,
                         removed=removed, kept_for=kept_for, panel_worker_cpu_seconds=panel_cpu,
                         session_worker_cpu_seconds=cpu_seconds(session), launches=len(session),
                         peak_worker_rss_bytes=max((row["peak_rss_bytes"] for row in session), default=0),
                         peak_sampled_threads=max((row["peak_sampled_threads"] for row in session), default=0))


def next_step(seal, grade):
    if seal["remaining"]:
        return "Resume the sealed 720-letter panel on lane 2 in its published order with the frozen allocations."
    if not grade:
        return "Grade the published run cases and keep the designated holdouts sealed."
    if seal["futility_commit"]:
        return ("Test a changed 43-card row-candidate menu on fresh opened 720-letter plants before using "
                "the sealed EN1 and FI1 holdouts.")
    if grade["status"] == "PASS_PRACTICE":
        return "Test whether a wider move-row menu recovers fresh opened 43-card plants at 600 supplied letters."
    return "Test a changed 43-card row-candidate menu on fresh opened 720-letter plants."


def report(seal, grade, diagnoses, scale, retained):
    next_task = next_step(seal, grade)
    lines = ["# Sealed 43-card practice at 720 supplied letters · Session 3", ""]
    oracle_reads = [f"{label.upper()} with planted {field}"
                    for label, diagnosis in diagnoses.items() for field in ("rows", "names")
                    if reading(diagnosis.get(field, {})).get("qualifying")]
    if grade:
        verdict = "passed" if grade["status"] == "PASS_PRACTICE" else "did not pass"
        outcome = f"The frozen 720-letter panel {verdict}. {grade['qualifying']} of {grade['graded_plants']} run plants qualified."
        if seal["futility_commit"]:
            outcome += " Two misses made the required 3 of 4 impossible."
        lines.append(f"**{outcome}**")
    else:
        outcome = f"The sealed 720-letter panel remains ungraded with {len(seal['finished'])}/6 decisions pushed."
        lines.append(f"**{outcome}**")
    checked = rt.read(path("STAGE0_S3"))
    lines.extend(["", f"Started {rt.read(frozen.START)['start_utc']} with a four-hour awake limit and "
                  "a 1,500-second reserve. Each plant had 307 hidden letters. The panel earns zero owner-gate credit.", ""])
    if checked["status"] == "PASS":
        lines.append("The freeze, intake, all six packet/root pairs, EN0 decision and session 2 checkpoint matched. "
                     "The known-key test and exact 1724 replay both reproduced all nine messages in both directions. "
                     "The unchanged five-GiB guard rejected the oversized allocation. The evaluator's permissions "
                     "and timestamps matched session 2. The first check used the superseded session 2 checkpoint "
                     "revision. The published resume correction matched before any worker launch.")
    else:
        lines.append(f"Stage 0 stopped on {checked['reason']}.")
    if seal["futility_rule_commit"]:
        lines.extend(["", f"The futility rule was pushed before FI0 in `{seal['futility_rule_commit'][:12]}`."])
    if seal["futility_commit"]:
        lines.append(f"Futility fired in `{seal['futility_commit'][:12]}`. EN1 and FI1 were held sealed for a "
                     "later test of a changed candidate menu. Both shuffles kept their original order and caps.")
    decisions = {label: rt.read(path(seal["tags"][label])) for label in ORDER if label in seal["finished"]}
    if decisions:
        lines.extend(["", "| Case | Decision | Route | Correct / 1,027 | CPU s | Commit |",
                      "| --- | --- | --- | ---: | ---: | --- |"])
        for label, row in decisions.items():
            score = grade["grades"].get(label, {}).get("correct") if grade else None
            lines.append(f"| {label.upper()} | {TIERS.get(row['status'], row['status'])} | {row['route']} | "
                         f"{'—' if score is None else f'{score:,}'} | {row['cpu_seconds']:,.1f} | "
                         f"`{seal['finished'][label][:12]}` |")
    if decisions.get("fi0", {}).get("status") == "LEGAL_KEY":
        lines.extend(["", "FI0's sealed replay contained readable Finnish passages in the hidden positions. "
                      "That observation used the solver replay alone."])
    if grade:
        if not grade["qualifying"] and all(row["status"] != "LEGAL_KEY" for row in decisions.values()):
            lines.extend(["", "The frozen searches produced no readable replay."])
        if oracle_reads:
            lines.extend(["", "Readable diagnostic text appeared for " + ", ".join(oracle_reads) + "."])
        lines.extend(["", "Grading requires at least 1,007 correct letters and a legal key that replays all "
                      "nine messages in both directions, certifying every residual. Each shuffle had a full "
                      "480-second allocation. A capped shuffle leaves keylessness unresolved."])
    elif seal["reason"]:
        lines.extend(["", seal["reason"], f"The evaluator stayed locked. Pending order is "
                      f"{', '.join(label.upper() for label in seal['remaining'])}. Grading and the miss probes "
                      "await the remaining pushed decisions."])
    if diagnoses:
        lines.extend(["", "| Miss | Wrong reset names | Wrong used rows | Absent from selected menu | "
                      "Absent from every stored menu | Planted rows | Planted names |",
                      "| --- | ---: | ---: | ---: | ---: | --- | --- |"])
        for label, diagnosis in diagnoses.items():
            final = diagnosis["menus"]["final"]
            lines.append(f"| {label.upper()} | {len(final['wrong_reset_names'])} | {len(final['wrong_used_rows'])} | "
                         f"{len(final['absent_from_selected_menu'])} | "
                         f"{len(final['absent_from_all_completed_starts_and_selected'])} | "
                         f"{arm_summary(diagnosis.get('rows', {}))} | {arm_summary(diagnosis.get('names', {}))} |")
        lines.extend(["", "The report-only probes used planted components after all decisions were pushed, "
                      "with up to 425 awake seconds per miss."])
    if scale["status"] == "COMPLETE":
        lines.extend(["", "| Cards | Lowest sealed supplied letters |", "| ---: | ---: |",
                      *(f"| {n} | {size} |" for n, size in scale["decks"].items()), "", scale["comparison"]])
    else:
        lines.extend(["", f"The deck-size comparison was deferred. {scale['reason']}"])
    lines.extend(["", f"The sealed searches used {retained['panel_worker_cpu_seconds']:,.1f} CPU s across sessions. "
                  f"Session 3 workers used {retained['session_worker_cpu_seconds']:,.1f} CPU s including controls "
                  f"and any diagnosis, with a peak of {retained['peak_worker_rss_bytes']/rt.GIB:.2f} GiB. "
                  f"Kept {retained['kept_bytes']/2**20:.1f} MiB for {retained['kept_for'].lower()}. "
                  f"Removed {len(retained['removed'])} bulk files. "
                  + ("The retained scratch was below 1 GiB." if retained["before_bytes"] <= rt.GIB else ""), "",
                  "[Session checkpoint](../results/bracket43_1726_20261124/SESSION3.json)", "",
                  f"NEXT: {next_task}", ""])
    NOTE.write_text("\n".join(lines))

    second = ("The matched shuffles yielded " + str(len(grade["shuffles"]["legal_key"])) + " legal keys."
              if grade else "The evaluator stays locked during any remaining sealed runs.")
    simple = (f"{grade['qualifying']} of {grade['graded_plants']} run plants qualified at 720 supplied letters."
              if grade else outcome)
    rows = [
        "# Step 1733 · Tier 1 rows", "", f"{simple} {second}", "",
        "| Tier 1 ID | Hypothesis and test | Verdict | Result |", "| --- | --- | --- | --- |",
        f"| 1733-SEALED43-PRECHECK | Reproduce both replay controls and the five-GiB guard. | UNCLEAR | "
        f"{checked['status']}. The sealed answers stayed locked during preflight. |",
        f"| 1733-SEALED43-720 | Test the frozen 720-letter pipeline on a sealed bilingual panel. | UNCLEAR | "
        f"{outcome} {second} |",
    ]
    if diagnoses:
        detail = " ".join(miss_description(label, diagnosis) for label, diagnosis in diagnoses.items())
        rows.append("| 1733-SEALED43-ORACLE | Compare stored move-row menus and probe the planted components. | "
                    f"UNCLEAR | {detail} |")
    rows.extend(["", "[Report](../SEALED43_720_S3_20261124.md)", ""])
    PENDING.write_text("\n".join(rows))


def main():
    rt.setup(path("STAGE0_S3_START"))
    assert rt.awake() < frozen.hard_end()
    seal = rt.read(path("SESSION3"))
    if seal is None:
        previous = rt.read(path("SESSION2"))
        seal = rt.checkpoint("SESSION3", **{k: previous[k] for k in
                             ("finished", "remaining", "inputs_commit", "freeze_commit", "order", "tags",
                              "progress", "evaluator_locked")}, status="UNOPENED_CONTINUATION",
                             reason=rt.read(path("STAGE0_S3"))["reason"], held_out=[],
                             futility_rule_commit=None, futility_commit=None,
                             resume=join([sys.executable, "-B", "scripts/bk1733_session.py", "resume", "4"]))
    locked(rt.read(path("SEALED_INPUTS")))
    grade = rt.read(path("STAGE2_S3_GRADE"))
    oracle = rt.read(path("STAGE2_S3_ORACLE")) or {}
    diagnoses = oracle.get("diagnoses", {})
    scale = scaling(grade, diagnoses)
    retained = retention(seal, grade)
    report(seal, grade, diagnoses, scale, retained)
    files = [path("SESSION3"), path("STAGE0_S3"), frozen.START, path("SESSION3_RETENTION"), path("STAGE3_S3"),
             rt.ROOT / "scripts/bk1733_report.py", rt.ROOT / "scripts/bk1733_preflight.py",
             rt.ROOT / "scripts/bk1733_grade.py", rt.ROOT / "scripts/bk1733_session.py", NOTE, PENDING]
    if scale["status"] == "COMPLETE":
        files.append(path("STAGE3_S3_START"))
    print("Report pushed", frozen.publish(files, "Report the sealed 720-letter practice panel session 3"), flush=True)


if __name__ == "__main__":
    main()
