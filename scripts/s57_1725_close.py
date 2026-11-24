"""Replay completed puzzle draws, record retained files, and publish the report."""
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify, write
import s57_1725_panel as panel
import s57_1725_run as run
from s57_1725_packets import cuts_for, labels_for

REPORT = ROOT / "notes/SEALED57_899_20261124.md"
PENDING = ROOT / "notes/pending/step1725_IDEAS_ROWS.md"
LINK = "../results/sealed57_899_1725_20261124/"
MODELS = ("en0", "fi0", "en1", "fi1")


def json_equal(left, right):
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def regenerate(intake, mode, rung):
    from cl1466_engine import load_case
    from dt1568_prepare import audit_root
    from nj1606_common import mask, protected_positions, replay, shuffle
    import px1695_packets as law
    from sp1665_search import prefix_case

    geometry = read(ROOT / law.GEOMETRY)
    branches = read(ROOT / law.CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    labels = labels_for(mode)
    works = read(run.file_of(intake["source_commitment"]))["works"]
    result = {}
    for label in labels:
        tag = panel.goal(label, mode, rung)
        answer = read(run.file_of(intake["commitments"][tag]))
        with patch.multiple(law, SEED=answer["base_seed"], LABELS=labels):
            plain, key, draws, provenance = law.source_and_packet(label, works[label], 57, geometry, branches)
        assert all(answer[field] == key[field] for field in ("q", "T", "plaintext"))
        assert json_equal(answer["draw"], draws) and json_equal(answer["provenance"], provenance)
        packet, root = run.pair_of(intake["inputs"][tag])
        cropped = mask(plain, cuts_for(rung))
        assert json_equal(cropped, read(packet))
        audit_root(read(root), prefix_case(load_case(packet)), key)
        result[label] = dict(replay=replay(cropped, key, "L1249"))
        if tag+"-shuffle" in intake["inputs"]:
            shifted, _ = shuffle(cropped, cuts_for(rung), protected_positions(), draws["seeds"]["shuffle"])
            path, null_root = run.pair_of(intake["inputs"][tag+"-shuffle"])
            assert json_equal(read(path), shifted) and pin(null_root)["sha256"] == pin(root)["sha256"]
            result[label]["shuffle_regenerated"] = True
    return result


def vault_state():
    if not panel.out("SEALED_INPUTS").exists():
        return None
    for folder in panel.seal_paths():
        folder.chmod(0)
    panel.locked()
    return "000"


def retention():
    records = []
    total = 0
    count = 0
    locked = set(panel.seal_paths())
    for root, dirs, files in os.walk(run.WORK):
        path = Path(root)
        dirs[:] = [name for name in dirs if path / name not in locked]
        for name in files:
            item = path / name
            size = item.stat().st_size
            count += 1
            total += size
            if size >= 1 << 20:
                records.append(pin(item))
    removed = []
    if total > run.GIB:
        # Keep every proposal, decision and input. The only eligible scratch
        # here consists of task-local solver logs and diagnostics.
        candidates = sorted((run.TMP / file for file in os.listdir(run.TMP) if file.endswith(".log")),
                            key=lambda path: path.stat().st_size, reverse=True)
        for path in candidates:
            if total <= run.GIB:
                break
            spec = pin(path)
            path.unlink()
            removed.append(spec)
            total -= spec["bytes"]
            count -= 1
    return run.checkpoint(
        "RETENTION", status="KEPT", root=str(run.WORK.relative_to(ROOT)), accessible_files=count,
        accessible_bytes=total, sha256_of_files_at_least_one_mib=records, removed=removed,
        restore_note="The locked directories are excluded from the accessible byte count. "
                     "The committed input seal has the answer and source commitment hashes. "
                     "Each answer holds its base and derived seeds. Unseal only after publication.",
        kept="Solver packets and roots, locked evaluator answers and source material, 16-start proposals "
             "and soft arrays, selected proposals, raw witnesses, decisions, and worker receipts.",
        regeneration="python -B scripts/s57_1725_close.py verify after all six decisions are pushed. "
                     "Use the repository's Python 3.12 environment. To replay search, use the committed "
                     "preregistration caps and case order with the retained solver packets and roots.")


def summary(grade, continued, decisions, blockage):
    if grade:
        if grade["status"] == "PASS":
            return ("Readable synthetic text appeared. Frozen v3 passed the sealed 899-letter test, "
                    f"with {grade['qualifying']} of 4 plants qualifying.")
        lead = ("A legal synthetic reading appeared." if any(row["route"] for row in grade["plants"].values())
                else "No sealed plant yielded readable output.")
        return f"{lead} Frozen v3 missed the 899-letter test with {grade['qualifying']} of 4 plants qualifying."
    if continued:
        legal = sum(row["case"]["primary"]["status"] == "REPLAY" or row["case"]["repair"]["status"] == "LEGAL_KEY"
                    for label, _, row in decisions if not label.endswith("-shuffle"))
        lead = "A legal synthetic reading appeared. " if legal else ""
        return f"{lead}{len(decisions)} of 6 decisions are on origin main. The panel remains sealed for session two."
    return f"{len(decisions)} of 6 decisions are on origin main. Grading stayed sealed because {blockage}."


def grade_cell(grade):
    if grade["correct"] is None:
        return "No reading", f"Engine {grade['primary'].lower().replace('_', ' ')} / repair {grade['repair'].lower().replace('_', ' ')}"
    return f"{grade['correct']:,}/1,027", "Engine" if grade["route"] == "engine" else "Exact row repair"


def split(grade):
    row = grade.get("diagnosis")
    if not row:
        return "—"
    absent_used = len(row["wrong_whole_rows_absent_from_menu"])
    absent_all = len(row["wrong_rows_absent_from_menu"])
    present_used = len(row["wrong_whole_rows"]) - absent_used
    present_all = len(row["wrong_rows"]) - absent_all
    return (f"{present_used}/{present_all} wrong rows with the planted candidate present, "
            f"{row['reset_names_wrong']} wrong names, {absent_used}/{absent_all} missing planted rows")


def shuffle_cell(status):
    return {"TIME_CAP": "Capped", "PROVED_KEYLESS": "Exhausted", "LEGAL_KEY": "Legal key"}[status]


def verify_draws():
    grade = read(panel.out("STAGE3"))
    assert grade and all(panel.confirm(panel.decision_path(label)) == grade["decision_commits"][label]
                         for label in panel.ORDER)
    for path in panel.seal_paths():
        path.chmod(0o700)
    try:
        checks = {"899": regenerate(read(panel.out("SEALED_INPUTS")), "sealed", 899)}
        optional = read(panel.out("STAGE4"))
        if optional and optional["status"] == "OPENED_REPORT_ONLY":
            checks["840"] = regenerate(optional["inputs"], "opened", 840)
        return run.checkpoint("VERIFICATION", status="PASS", regenerated=checks)
    finally:
        vault_state()


def close(blockage=None):
    free = free_disk()
    run.checkpoint("CLOSEOUT_START", status="RUNNING", free_bytes=free)
    grade = read(panel.out("STAGE3"))
    continued = read(panel.out("SESSION1"))
    recovery = panel.out("RECEIPT_RECOVERY")
    if continued and recovery.exists() and not panel.existing_commit(panel.out("SESSION1")):
        continued["resume_commands"] = [
            cmd.replace("s57_1725_panel.py", "s57_1725_receipts.py")
            for cmd in continued["resume_commands"]
        ]
        write(panel.out("SESSION1"), continued)
    optional = read(panel.out("STAGE4"))
    if optional is None:
        optional = run.checkpoint("STAGE4", status="UNRUN_PANEL_UNGRADED" if not grade else "UNRUN",
                                  reason="Optional opened rung requires all six decisions and grading.")
    if grade and not panel.out("VERIFICATION").exists():
        verify_draws()
    vault_mode = vault_state()
    kept = retention()
    decisions = []
    for label in panel.ORDER:
        path = panel.decision_path(label)
        commit = panel.existing_commit(path)
        if commit and panel.git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main",
                                check=False).returncode == 0:
            decisions.append((label, panel.confirm(path), read(path)))
    title = summary(grade, continued, decisions, blockage)
    head = ["# Sealed 57-card puzzle at 899 supplied letters · Step 1725", "", f"**{title}**", ""]
    freeze = panel.existing_commit(panel.out("PREREGISTRATION"))
    inputs = panel.existing_commit(panel.out("SEALED_INPUTS"))
    if freeze and inputs:
        head += [f"Frozen v3 used the original limits for every search. The preregistration `{freeze[:9]}` "
                 f"preceded the input seal `{inputs[:9]}`, which committed four plants and two matched "
                 f"shuffles. Each plant had 128 hidden letters. [Preregistration]({LINK}PREREGISTRATION.json) "
                 f"· [Input seal]({LINK}SEALED_INPUTS.json)", ""]
    if read(panel.out("STAGE0"))["status"] == "PASS":
        head += [f"The precheck replayed the prior Finnish witness at 1,027/1,027 letters and round-tripped "
                 f"all nine messages with the planted key. The 5 GiB guard rejected an oversized request "
                 f"before allocation. [Precheck]({LINK}STAGE0.json)", ""]
    if grade:
        head += ["| Plant | Correct letters | Route | Miss diagnosis, used / all rows |",
                 "| --- | ---: | --- | --- |"]
        for label in MODELS:
            row = grade["plants"][label]
            count, route = grade_cell(row)
            head.append(f"| {label.upper()} | {count} | {route} | {split(row)} |")
        head += ["", f"The English shuffle was {shuffle_cell(grade['shuffles']['en-shuffle']).lower()} and "
                 f"the Finnish shuffle was {shuffle_cell(grade['shuffles']['fi-shuffle']).lower()}. "
                 f"{grade['exhausted_shuffles']} exhausted, {grade['capped_shuffles']} capped and "
                 f"{grade['shuffle_keys']} yielded keys. The 57-card supplied-letter benchmark is "
                 f"{grade['supplied_letter_frontier']}. [Grades and oracle scores]({LINK}STAGE3.json)", ""]
        for label, row in grade["plants"].items():
            if row["route"] is not None:
                head += [f"{label.upper()} re-encrypted all nine messages, certifying "
                         f"{len(row['residuals'])} residual differences."]
            if "diagnosis" in row:
                diag = row["diagnosis"]
                head += [f"{label.upper()}'s selected proposal matched {diag['supplied_hits']} of 899 supplied "
                         f"letters. Fixing names gave {diag['names_fixed_hits']}, fixing rows gave "
                         f"{diag['rows_fixed_hits']}, and fixing both gave {diag['both_fixed_hits']}."]
        head.append("")
    elif continued:
        remaining = ", ".join(label.upper() for label in continued["remaining"])
        head += [f"The next session starts with {remaining}. {continued['reason']} "
                 f"[Session handoff and resume commands]({LINK}SESSION1.json)", ""]
    if decisions:
        head += ["Pushed blind decisions in case order. " +
                 ", ".join(f"{label.upper()} `{commit[:9]}`" for label, commit, _ in decisions) + ".", ""]
    if recovery.exists():
        head += [f"A receipt field collision interrupted the first publication. The stored EN0 decision "
                 f"was published without rerunning the search. [Recovery receipt]({LINK}RECEIPT_RECOVERY.json)", ""]
    if optional["status"] == "OPENED_REPORT_ONLY":
        row = optional["plants"]["en0"]
        count, route = grade_cell(row)
        result = (f"gave {count} via {route.lower()}" if row["route"] else f"yielded no legal reading after {route.lower()}")
        head += [f"The opened 840-letter English plant {result}. The matched shuffle verdict was "
                 f"`{shuffle_cell(optional['shuffles']['en-shuffle']).lower()}`. "
                 f"The proposal had {split(row)} (used / all). "
                 f"Supplied matches were {row['diagnosis']['supplied_hits']} in the proposal, "
                 f"{row['diagnosis']['names_fixed_hits']} with planted names, "
                 f"{row['diagnosis']['rows_fixed_hits']} with planted rows and "
                 f"{row['diagnosis']['both_fixed_hits']} with both. [840 receipt]({LINK}STAGE4.json)", ""]
        if row["route"] is not None:
            head += [f"The 840-letter key re-encrypted all nine messages. "
                     f"That certified {len(row['residuals'])} residual differences.", ""]
    elif optional["status"] == "UNRUN_TIME_LIMIT":
        head += [f"The optional 840-letter run stayed unrun. The full allocations needed "
                 f"{optional['full_allocation_bound']:,} seconds with "
                 f"{optional['available_before_reserve']:,.0f} seconds before the reserve. "
                 f"[840 time check]({LINK}STAGE4.json)", ""]
    else:
        head += [f"The optional 840-letter run stayed unrun. [840 checkpoint]({LINK}STAGE4.json)", ""]
    resources = panel.elapsed_cpu()
    status = "COMPLETE" if grade else "SEALED_CONTINUATION" if continued else "BLOCKED"
    result = run.checkpoint("CLOSEOUT", status=status, commits={label: commit for label, commit, _ in decisions},
                            preregistration_commit=freeze, intake_commit=inputs,
                            answer_directory_mode=vault_mode, blockage=blockage, **resources)
    head += [f"The clock started at {read(panel.out('START'))['start_utc']}. At closeout, "
             f"{result['awake_seconds']:,.1f} awake seconds had elapsed. "
             f"{resources['worker_count']} reaped workers used {resources['worker_cpu_seconds']:,.3f} CPU seconds, "
             f"with {resources['peak_rss_bytes']/run.GIB:.2f} GiB peak RSS and "
             f"{resources['max_sampled_threads']} sampled thread per worker. "
             f"The retained inputs, locked answers, proposals and decisions are under "
             f"`generated/sealed57_899_1725/` ({kept['accessible_bytes']/2**20:,.1f} MiB outside the locked "
             f"directories). [Resources]({LINK}CLOSEOUT.json) · [Retention]({LINK}RETENTION.json)", ""]
    next_task = ("Resume the remaining sealed cases in lane 3, then grade after all six decisions are pushed."
                 if continued and not grade else
                 "Run an opened 57-card English 840-letter control with frozen v3 and its matched shuffle."
                 if grade and grade["status"] == "PASS" and optional["status"] != "OPENED_REPORT_ONLY" else
                 "Test one proposal correction on a fresh opened English 840-letter plant using the miss diagnosis."
                 if grade and grade["status"] == "PASS" and not optional["qualifying"] else
                 "Run a fresh 57-card Finnish 840-letter opened control with frozen v3 and its matched shuffle."
                 if grade and grade["status"] == "PASS" else
                 "Use the sealed misses' oracle split to choose one proposal correction on fresh opened 899-letter plants."
                 if grade else "Resolve the documented blocker and resume the same sealed protocol.")
    head += ["NEXT: " + next_task, ""]
    REPORT.write_text("\n".join(head))
    answer = ("The 57-card practice benchmark moved to 899 supplied letters." if grade and grade["status"] == "PASS"
              else "The 57-card practice benchmark remains at 960 supplied letters.")
    if grade:
        counts = ", ".join(f"{label.upper()} {grade_cell(grade['plants'][label])[0]}" for label in MODELS)
        detail = (f"{grade['qualifying']}/4 qualified. {counts}. Shuffles capped "
                  f"{grade['capped_shuffles']}, exhausted {grade['exhausted_shuffles']}, keys {grade['shuffle_keys']}.")
    else:
        detail = f"{len(decisions)}/6 decisions were pushed and the answers stayed sealed."
    rows = [
        "# Step 1725 · Tier 1 rows", "", f"{title.split('. ')[-1].rstrip('.')}. {answer}", "",
        "| Tier 1 ID | Hypothesis and test | Verdict | Result |",
        "| --- | --- | --- | --- |",
        "| 1725-SEALED57-PRECHECK | Reproduce the frozen v3 pins and opened Finnish witness exactly. | "
        "UNCLEAR | Zero differences over 1,027 letters and all nine messages on the opened witness. |",
        f"| 1725-SEALED57-899 | Run frozen v3 on four fresh bilingual plants at 899 and two matched shuffles. | "
        f"{'NOTHING' if grade and grade['status'] == 'MISS' else 'UNCLEAR'} | {detail} |",
        f"| 1725-SEALED57-840 | Check one fresh English 840-letter plant if time allows. | UNCLEAR | "
        f"{grade_cell(optional['plants']['en0'])[0] if optional['status'] == 'OPENED_REPORT_ONLY' else 'Unrun.'} |",
        "", "[Report](../SEALED57_899_20261124.md)", ""]
    PENDING.parent.mkdir(exist_ok=True)
    PENDING.write_text("\n".join(rows))
    files = [PENDING, ROOT / "scripts/s57_1725_close.py"]
    for label in ("PREREGISTRATION_PUSH", "STAGE1", "STAGE2_START", "STAGE2", "SESSION1",
                  "STAGE3_START", "STAGE3", "STAGE4_START", "STAGE4", "VERIFICATION",
                  "CLOSEOUT_START", "CLOSEOUT", "RETENTION"):
        path = panel.out(label)
        if path.exists():
            files.append(path)
    assert awake() < run.hard_end()
    print(panel.publish("Report step 1725 sealed 57-card 899-letter puzzle panel", REPORT, *files), flush=True)


if __name__ == "__main__":
    run.initialize()
    if sys.argv[1:] == ["verify"]:
        verify_draws()
    else:
        close(*sys.argv[1:])
