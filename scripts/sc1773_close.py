"""Write the side-lane report, tracked table and local retention receipt."""
from pathlib import Path

from ft1578_runtime import GIB, ROOT, environment, free_disk, pin, read
from sc1773_gate import OUT, WORK, check_clock, checkpoint
from sc1773_packets import INTAKE, PROTOCOL
from sc1773_run import decision_path
from s83_1739_panel import MATCH, ORDER, PLANTS
from se1731_panel import confirm_pushed, publish

REPORT = ROOT / "notes/SEALCRIB720_20261125.md"
PENDING = ROOT / "notes/pending/step1773_IDEAS_ROWS.md"
REL = "../results/" + OUT.name


def retained():
    # Use names under this task's own ignored directory. Locked bytes stay closed.
    files = [p for p in WORK.rglob("*") if p.is_file()]
    before = sum(p.stat().st_size for p in files)
    removed = []
    if before > GIB:
        temps = WORK / "tmp"
        for p in files:
            if p.is_relative_to(temps):
                p.unlink()
                removed.append(str(p.relative_to(WORK)))
    intake = read(INTAKE) or {}
    return dict(before_bytes=before, after_bytes=sum(p.stat().st_size for p in files if p.exists()),
                removed_temporary_files=removed, disk_free_bytes=free_disk(),
                retained="Six solver packets and their roots, locked evaluator files, source text, the frozen "
                         "native tools, proposal checkpoints, and reader witnesses for resumption or audit.",
                commitments=intake.get("answer_commitments"), private_seed_commitment=intake.get("private_seed_commitment"),
                solver_inputs=intake.get("inputs"),
                local_work="generated/sealcrib720_1773",
                resume="Continue only in a new owner-authorized awake window if the original one expires. "
                       "Use the pinned lane-local inputs and saved completed starts and phases. Grade with "
                       "python -B scripts/sc1773_grade.py after the six decisions are pushed.",
                reproduction="The Stage 0 receipt gives the native build recipes. The protocol pins text sources, "
                             "packet builder, allocation and model. After grading the locked seed commitment can "
                             "regenerate the same private draws with that builder. Solver receipts record all "
                             "committed start and replay hashes.")


def summary():
    rule, intake, grade, diagnostic = (read(p) for p in (PROTOCOL, INTAKE, OUT / "GRADE.json", OUT / "DIAGNOSTICS.json"))
    stage = read(OUT / "STAGE2.json")
    stage0 = read(OUT / "STAGE0.json")
    decided = {tag: read(decision_path(tag)) for tag in ORDER if decision_path(tag).exists()}
    for tag in decided:
        confirm_pushed(decision_path(tag))
    pending = [tag for tag in ORDER if tag not in decided]
    records = grade["cases"] if grade else {}
    readable = bool(grade and any(records[tag]["qualifies"] for tag in PLANTS))
    if grade:
        result = f"{grade['plants_qualified']}/4 plants qualified and {grade['controls_qualified']}/2 shuffles returned no key within the frozen rule"
        verdict = "passed" if grade["status"] == "PASS" else "did not pass"
        lead = f"{'Readable synthetic text appeared. ' if readable else 'No qualifying synthetic read appeared. '}The concentrated 720-letter panel {verdict}. {result}."
        next_task = ("Test the same reader on a fresh sealed synthetic panel using the shorter or interior crib "
                    "shape that can be justified for the Eyes." if verdict == "passed" else
                    "Run a fresh sealed C840 practice panel with the same v4w reader and two matched shuffles.")
        implications = ("The pass measures recovery when six whole messages and a seventh-message prefix are "
                        "supplied. An Eye crib test still needs independently justified passages and validation "
                        "of their lengths, positions and reset framing." if verdict == "passed" else
                        "The sealed result gives no basis to use 720 concentrated letters as a minimum for an "
                        "Eye crib test. The prior sealed 840-letter spread benchmark measures a different allocation.")
    elif intake:
        result = f"{len(decided)}/6 decisions pushed, with answers sealed"
        lead = f"The concentrated 720-letter panel remains ungraded. {result.capitalize()}."
        next_task = "Finish the remaining sealed C720 decisions under the pushed protocol, then grade all six."
        implications = "The remaining decisions are required to judge this crib shape for an Eye test."
    else:
        error = stage0.get("failed_check", "publication of the source and packet commitments")
        result = "0/6 decisions, no private evaluation"
        lead = f"The concentrated 720-letter panel stopped before search at {error}. No readable output appeared."
        next_task = "Resolve the recorded preflight blocker before drawing or searching the sealed C720 panel."
        implications = "There is no fresh practice result for an Eye crib test."

    md = ["# Sealed 720-letter concentrated crib panel", "", lead, ""]
    if intake:
        md.extend([
            "The frozen allocation supplies six whole messages and 43 letters of E4. Shared reset-anchored glyph paths "
            "add the separately counted inferred letters. Each plant receives all 19 work-count starts and a "
            "1,500 CPU-second reader. The shuffles reuse only byte-identical proposer inputs and receive their own readers. "
            f"[Freeze]({REL}/FREEZE.json) · [Input commitments]({REL}/SEALED_INPUTS.json)", "",
            "| Case | Supplied + inferred | Correct letters | Proposal CPU s | Reader CPU s | Decision |",
            "|---|---:|---:|---:|---:|---|",
        ])
        for tag in ORDER:
            row, rating = decided.get(tag), records.get(tag, {})
            count = rating.get("correct")
            spec = intake["inputs"][tag]
            correct = f"{count}/1,027" if count is not None else "—"
            md.append(f"| {tag} | 720 + {spec['inferred']} | {correct} | "
                      + (f"{row['proposal_cpu_seconds']:.2f} | {row['cpu_seconds']:.2f} | "
                         f"[{row['status']}]({REL}/{decision_path(tag).name}) |" if row else "— | — | Pending |"))
        md.append("")
    if diagnostic:
        md.extend(["A structural absence means a used move row has no occurrence followed by a known emission.", "",
                   "| Plant | C720 absent | Spread 720 absent | Selected menu omissions on a miss | True-row replay |",
                   "|---|---:|---:|---:|---|"])
        for tag in PLANTS:
            row = diagnostic["cases"][tag]
            a = len(row["exposure"]["C"]["effective"]["absent_rows"])
            b = len(row["exposure"]["S"]["effective"]["absent_rows"])
            oracle = row.get("true_rows")
            oracle_label = "—" if not oracle else (
                f"{oracle['status']}, {oracle.get('correct', '—')} correct, "
                f"{oracle.get('timing', {}).get('cpu_seconds', 0):.2f} CPU s")
            md.append(f"| {tag} | {a} | {b} | {row.get('selected_menu_omissions', '—')} | {oracle_label} |")
        md.extend(["", f"The replay fixes the planted move rows and keeps the reset names hidden. [Report-only receipt]({REL}/DIAGNOSTICS.json)", ""])
    elif pending and intake:
        md.extend([f"Pending cases are {', '.join(pending)}. The answer-side row counts and true-row replays follow grading.", ""])

    if rule:
        md.extend(["| Solver | Cards | Model | Allocation | Supplied + inferred | Sealed result | Budget |",
                   "|---|---:|---|---|---|---|---|",
                   f"| Frozen v4w | 83 | L1249 floor | C | 720 + "
                   f"{', '.join(str(intake['inputs'][tag]['inferred']) for tag in PLANTS) if intake else 'pending'} | "
                   f"{result} | 19 starts and 1,500 CPU s per reader |", ""])
    if (OUT / "RECEIPT_ROUTING_CORRECTION.json").exists():
        md.extend(["The wrapper initially wrote EN0's proposal receipt into the older study folder. "
                   "The path correction moved the new receipt and retained the completed starts and reader phases. "
                   f"[Correction]({REL}/RECEIPT_ROUTING_CORRECTION.json)", ""])
    if grade:
        md.extend([f"All six decisions were pushed before opening the four answers. The grade checks legal nine-message "
                   f"re-encryption for each candidate and treats capped shuffles as unresolved. [Grade]({REL}/GRADE.json)", ""])
    md.extend([implications, "",
               "The frozen floor sites are `floor(83*x/27)` for `x=0..26`, ending at 79. The archive preflight "
               "reconstructed the Finnish packet, root and proposer bytes, verified the 5 GiB launch cap and "
               "replayed nine fresh throwaway messages. The strict rebuild recovered the exact reader library "
               "from the published lane 3 pin. A preliminary Git metadata query counted names across tracked results. "
               f"[Preflight]({REL}/STAGE0.json)", "",
               f"Local packets, commitments and solver evidence are retained for audit or continuation. [Retention]({REL}/RETENTION.json)",
               "", f"NEXT: {next_task}", ""])
    REPORT.write_text("\n".join(md))

    verdict = "SIGNAL" if grade and grade["status"] == "PASS" else "NOTHING" if grade else "UNCLEAR"
    if grade:
        pending_summary = (f"The sealed 720-letter concentrated crib panel {('passed' if grade['status'] == 'PASS' else 'did not pass')}, "
                           f"with {result}. Its practice result covers six whole messages and a seventh-message prefix.")
    elif intake:
        pending_summary = (f"The concentrated 720-letter panel has {len(decided)} of six decisions pushed. "
                           "The answers stay sealed until the remaining decisions are pushed.")
    else:
        pending_summary = ("The concentrated 720-letter panel stopped before its search. "
                           "The preflight receipt identifies the blocker.")
    PENDING.parent.mkdir(exist_ok=True)
    PENDING.write_text(
        "# Step 1773 Tier 1 row\n\n"
        "| Hypothesis | Expected observation | Test | Outcome | Numerical result |\n"
        "|---|---|---|---|---|\n"
        "| Concentrated known text can lower the sealed 83-card recovery requirement to 720 supplied letters. | "
        "At least 3/4 plants recover 1,007 of 1,027 letters with exact legal replay, and two shuffles give no key. | "
        "Frozen v4w on four fresh books with whole-message cribs and two matched shuffles. | "
        f"{verdict} | {result}. |\n\n"
        f"{pending_summary}\n"
    )
    return grade, stage


def close():
    check_clock()
    checkpoint("RETENTION", status="RECORDED", **retained())
    grade, stage = summary()
    checkpoint("CLOSEOUT", status=grade["status"] if grade else (stage or {}).get("status", "STOPPED"),
               report=pin(REPORT), pending_row=pin(PENDING))
    publish("Report the sealed concentrated 720-letter practice panel",
            [REPORT, PENDING, OUT / "RETENTION.json", OUT / "CLOSEOUT.json", Path(__file__).resolve()])


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
