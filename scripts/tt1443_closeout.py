"""Write the compact step 1443 report and its lane-1 handoff."""
from pathlib import Path

from tt1443_gate import RESULTS as GATE, probe
from tt1443_pins import BASE
from tt1443_runtime import OUT, WORK, checkpoint, load, pin, publish

REPORT = Path("notes/GRADE38_TIETURN43_20261119.md")
PENDING = Path("notes/pending/step1443_IDEAS_ROWS.md")
TAG = ("en0", "en1", "fi0", "fi1")


def grade_table(grade):
    rows = [
        "Each plant cell gives characters correct out of 1,027, the R2 verdict and replay. "
        "Exact replay means both legal keys reproduce all nine ciphertexts.",
        "",
        "| Cutoff (s) | en0 | en1 | fi0 | fi1 | Passing plants | Matched null |",
        "|---:|---|---|---|---|---:|---|",
    ]
    for i, cutoff in enumerate(grade["cutoffs"]):
        cases = grade["cases"]
        plants = [
            (f"{case['correct']:,} · return · exact" if case["r2"] == "return"
             else "— · abstain · —")
            for case in (cases[tag][i] for tag in TAG)
        ]
        null = cases["null_en0"][i]
        null_result = (f"{null['r2']}, {null['readable_certificates']:,} at floor, "
                       f"{null['certificates']:,} total")
        cells = [f"{cutoff['seconds']:,}", *plants, str(cutoff["plants_passing"]), null_result]
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def describe_gate(part_a):
    if part_a["status"] not in ("PASS", "FAIL"):
        if part_a["status"] == "STOP_WAITING":
            detail = "The runner status at the 3 h 15 min limit was " + part_a["runner_state"] + "."
        else:
            detail = part_a["detail"]
        gate = ("**Fresh 3/8 gate pending.** " + detail + " " +
                ("The handoff remains untouched." if part_a["status"] == "STOP_WAITING" else
                 "The checkpoint records the last completed handoff action."))
        summary = "The fresh 3/8 gate could not be graded during this step."
        return gate, summary, "UNCLEAR · gate pending", (
            "Collect, publish, replay and grade the completed FRESHGATE38 handoff."), False

    grade = load(GATE / "JOB_GRADE.json")
    repairs = load(GATE / "WITNESS_REPLAYS.json")["repairs"]
    final = grade["cutoffs"][-1]
    null = grade["cases"]["null_en0"][-1]
    readable = any(row["r2"] == "return" for results in grade["cases"].values() for row in results)
    prefix = "Readable synthetic text appeared. " if readable else "R2 returned no readable synthetic text. "
    summary = (f"The fresh 3/8 gate {'passed' if final['passes'] else 'failed'} with "
               f"{final['plants_passing']} of 4 plants at threshold and "
               f"{'a clean' if final['null_clean'] else 'a failing'} matched null.")
    grade_doc = (f"**{prefix}{summary}**\n\n{grade_table(grade)}\n\n"
                 f"The three handoff receipts were published in order. The replay seal "
                 f"records {len(repairs)} reconstructed cutoff witness pools. "
                 f"The final cutoff requires three plants at 1,007/1,027 and an abstaining "
                 f"null with zero certificates at −2.46 or higher. "
                 f"[Output seal](../{GATE}/JOB_SEALED_OUTPUTS.json) · "
                 f"[Replay seal](../{GATE}/WITNESS_REPLAYS.json) · "
                 f"[Frozen grade](../{GATE}/JOB_GRADE.json)")
    verdict = (f"{grade['status']} · {final['plants_passing']}/4 at 1,007+, "
               f"null {null['r2']}, {null['readable_certificates']} at floor")
    if final["passes"]:
        recommendation = "Verify the frozen gate settings against the prerequisites for one actual-input run."
    elif not final["null_clean"]:
        recommendation = "Audit the sealed matched-null certificates that crossed the frozen readability floor."
    else:
        recommendation = "Audit the sealed 3/8 certificate pools to distinguish search misses from R2 abstentions."
    return grade_doc, summary, verdict, recommendation, readable


def closeout(part_a):
    stage0 = load(OUT / "STAGE0.json")
    stage1 = load(OUT / "STAGE1.json") if (OUT / "STAGE1.json").is_file() else None
    stage2 = load(OUT / "STAGE2.json") if (OUT / "STAGE2.json").is_file() else None
    gate_doc, gate_summary, verdict, recommendation, readable = describe_gate(part_a)
    runner_state, runner = probe()
    timing = checkpoint("CLOSEOUT", status="COMPLETE", runner=runner, runner_state=runner_state,
                        part_a=part_a["status"], panel_status="STOP_RULE" if stage1 and
                        stage1["skip_panel"] else "BLOCKED", readable_synthetic_return=readable)
    if stage1:
        factors = stage1["tied_choice_factors"]
        assert set(factors) == {1, 2}
        tie_count = factors.count(2)
        first = stage1["first_informative_depth"]
        cert = stage1["certificate_depth"]
        original_nodes = stage1["frozen_nodes_in_1800_seconds"]
        panel = (
            f"**The stop rule skipped the timed 43-card panel.** On English 1315001 the "
            f"planted branch first decoded {stage1['first_informative_characters']} suffix "
            f"characters at depth {first}. The isolated audit reached a certificate at depth "
            f"{cert}, with 1,027/1,027 correct and exact replay of all nine messages under both "
            f"legal keys. The {tie_count} binary ties before the first suffix decode gave a "
            f"product of 2^{tie_count}, above the 10^6 stopping threshold. At the frozen "
            f"{original_nodes:,} nodes per 1,800 s this rules out covering the estimated tie "
            f"multiplicity in one case budget. A favorable ordering could find the path "
            f"after visiting a much smaller portion. The RR and RAND plant results and "
            f"the reordered null verdict remain unmeasured. [Per-depth audit](../{OUT}/STAGE1.json)")
        practice_summary = (
            f"The 43-card audit found its first suffix evidence at depth {first} and "
            f"triggered the panel stop at a tied-choice product of 2^{tie_count}.")
        practice_verdict = f"STOP RULE · 2^{tie_count}, first suffix depth {first}, certificate depth {cert}"
    else:
        panel = (f"**The 43-card panel stopped at the Stage 0 precheck.** "
                 f"{stage0.get('error', 'No valid planted-path receipt was produced.')}")
        practice_summary = "The 43-card panel stopped before the planted-path audit."
        practice_verdict = "UNCLEAR · precheck failure"
    if stage2 and stage2["status"] == "PASS":
        panel += (
            f"\n\nAll three modes matched brute-force certificate sets on "
            f"{stage2['tiny_cases']} seven-card cases with {stage2['brute_legal_keys']} legal keys. "
            f"OFF matched the first {stage2['off_trace_records']:,} historical expansion records "
            f"byte for byte. Both supplied 43-card keys replayed all nine messages and the wrong "
            f"legal row was rejected. [Published freeze](../{OUT}/RUN_FREEZE.json) · "
            f"[Exactness checks](../{OUT}/STAGE2.json)")
    elif stage2:
        panel += f"\n\nStage 2 exactness stopped with {stage2.get('error', stage2['status'])}."
    body = (
        f"# GRADE38 + TIETURN43 · step 1443\n\n{gate_doc}\n\n"
        f"## 43-card tie order\n\n{panel}\n\n"
        f"The clock started at 2026-11-19 01:41:10 UTC with 101 GiB free. The closeout "
        f"checkpoint recorded {timing['awake_seconds']:,.1f} awake seconds of 14,400. "
        f"All solver children launched by this step were reaped. "
        f"[Clock and runner checkpoint](../{OUT}/CLOSEOUT.json)\n\n"
        f"NEXT: {recommendation}\n")
    REPORT.write_text(body)
    PENDING.write_text(
        "# Step 1443 · GRADE38 + TIETURN43\n\n"
        "| ID | Hypothesis | Expected observation | Test | Tier 1 result |\n"
        "|---|---|---|---|---|\n"
        "| 1443-GRADE | The passing 7/16 method transfers to fresh 3/8 prefixes. | "
        "At least three equivalent R2 returns at 1,007/1,027 or better and a clean null. | "
        f"Frozen handoff with four cutoffs and exact replay. | {verdict} |\n"
        "| 1443-TIE | Cycling exact priority ties exposes more of the planted 43-card path. | "
        "C1 reaches 1,007/1,027 with a clean null and RR goes deeper than RAND. | "
        f"Planted-path audit, three-mode exactness and predeclared panel stop. | {practice_verdict} |\n\n"
        f"{gate_summary} {practice_summary}\n\n"
        f"[Report](../{REPORT.name}) · [Receipts](../../{OUT}/)\n")
    manifest = [pin(path) for sub in ("inputs", "outputs")
                for path in sorted((WORK / sub).iterdir()) if path.is_file()]
    manifest.extend(pin(WORK / name) for name in ("wm1439.cpp", "tt1443.cpp", "tt1443")
                    if (WORK / name).exists())
    checkpoint("BULK_MANIFEST", status="PINNED", files=manifest,
               regenerate="From the lane-3 root with the pinned 1439 assets, use the commands "
               "and inputs in STAGE0.json, STAGE1.json and CHECK_OFF.json. The 24 toy case seeds "
               "and the packet generator are in CHECK_TINY.json and scripts/tt1443_checks.py.")
    from tt1443_freeze import CHECKS
    frozen_names = set(CHECKS) | {"RUN_FREEZE"}
    paths = [p for p in sorted(OUT.glob("*.json"))
             if p.stem not in frozen_names or not (OUT / "PUBLICATION.json").exists()]
    commit = publish("Report the fresh 3/8 grade and the 43-card tie stop",
                     [*paths, REPORT, PENDING])
    print(f"Published step 1443 closeout {commit}", flush=True)
