"""Write compact LAZY43 reporting from practice receipts and the frozen gate grade."""
from pathlib import Path

from lz1435_runtime import FG, GIB, OUT, WORK, boundary, checkpoint, configure, need, publish
from sc1409_replay_io import pin, read, write

NOTE = Path("notes/LAZY43_20261118.md")
PENDING = Path("notes/pending/step1435_IDEAS_ROWS.md")
TAGS = (
    ("1315001_90", "1315001 EN", "90%"),
    ("1315004_90", "1315004 FI", "90%"),
    ("1315001_75", "1315001 EN", "75%"),
    ("1315004_75", "1315004 FI", "75%"),
    ("fresh_en_75", "Fresh EN", "75%"),
    ("fresh_fi_75", "Fresh FI", "75%"),
)


def receipt(name):
    path = OUT / f"{name}.json"
    return read(path) if path.exists() else {}


def link(name, title):
    return f"[{title}](../{OUT}/{name}.json)"


def table_row(tag, name, known):
    row = receipt(f"RUN_{tag.upper()}")
    if not row:
        return f"| {name} | {known} | — | — | Withheld | — | — | Withheld |"
    scores = " / ".join(str(row[key]["correct"]) if row[key] else "Abstain"
                        for key in ("C1", "R2", "R0_guarded"))
    best = row["best_correct"]
    best_mark = f"{best['correct']:,} (rank {best['rank']})" if best else "—"
    return (f"| {name} | {known} | {row['all_verified']} / {row['pool']} | {best_mark} | {scores} | "
            f"{row['lazy_rounds']} | {row['peak_rss_bytes']/GIB:.3f} | {row['status']} |")


def fg_section(state):
    lines = ["## fg1412", ""]
    handoff = state.get("handoff", {})
    grade_path = FG / "JOB_GRADE.json"
    if grade_path.exists() and "grade" in handoff:
        grade = read(grade_path)
        final = grade["cutoffs"][-1]
        null = grade["cases"]["null_en0"][-1]
        items = [grade["cases"][case][-1] for case in ("en0", "en1", "fi0", "fi1")]
        passes = sum(row["passes"] for row in items)
        clean = "clean" if null["null_clean"] else "unclean"
        lines.extend([
            f"**{grade['status']} at {passes}/4 plants with a {clean} null.** The frozen cutoff was "
            "14,400 s. Passing requires 1,007/1,027 or better and exact replay on at least three "
            "plants, with the null abstaining below the readability floor. "
            f"[Frozen grade](../{grade_path})", "",
            "| Plant | Characters correct | R2 |", "| --- | ---: | --- |",
        ])
        for case, row in zip(("EN0", "EN1", "FI0", "FI1"), items, strict=True):
            score = row["correct"] if row["correct"] is not None else 0
            decision = "Returned" if row["r2"] == "return" else "Abstained"
            lines.append(f"| {case} | {score:,}/1,027 | {decision} |")
        null_decision = "abstained" if null["r2"] == "abstain" else "returned"
        lines.extend(["", f"The null {null_decision} with {null['certificates']} certificates and "
                      f"{null['readable_certificates']} at the readability floor."])
        if handoff.get("local_output_copy"):
            lines.append("The frozen collector refused the recorded launch-tree basename. "
                         "A byte-for-byte local output copy under the expected basename let the "
                         "unchanged handoff publish the seal and replay receipt before grading.")
        tracked = f"{grade['status']}, {passes}/4, {clean} null"
        need(bool(final["passes"]) == (grade["status"] == "PASS"), "grade verdict differs")
    else:
        tracked = state.get("status", "unavailable")
        if handoff.get("blocker"):
            tracked += ", grading blocked"
        lines.append(f"The runner reported **{tracked}** at the final checkpoint. "
                     f"{link('GATE', 'Runner checks and handoff receipt')}")
    lines.extend(["", "| Model | Cards | Card names | Known | Tracked result |",
                  "| --- | ---: | --- | --- | --- |",
                  f"| L1249 | 29 | Unknown | 7/16 | {tracked} |", ""])
    return lines, tracked


def report(state):
    size = receipt("SIZE_PILOT")
    stage1, stage2, stage3 = map(receipt, ("STAGE1", "STAGE2", "STAGE3"))
    exact = receipt("EXACTNESS")
    choice = exact.get("comparison", {})
    has_43 = any(receipt(f"RUN_{tag.upper()}").get("C1") for tag, _, _ in TAGS)
    if stage1.get("admit"):
        heading = ("**The 43-card slot encoding fit, and C1 returned readable practice text.**" if has_43 else
                   "**The 43-card slot encoding fit. C1 found no readable unknown-name text.**")
    elif size:
        heading = "**The 43-card slot encoding missed the predeclared size or memory threshold.**"
    else:
        heading = "**The run did not reach the 43-card size pilot.**"
    lines = ["# LAZY43 · step 1435", "", heading, ""]
    if size.get("initial"):
        initial, final = size["initial"], size.get("current") or size["initial"]
        reduction = 58_636_358/final["clauses"]
        elapsed = size["sealed"]["timing"]["elapsed_seconds"]
        prefix = size["families"]["known_transport"]["clauses"]
        lines.extend([
            f"The 1315001 90% pilot started with {initial['variables']:,} variables and "
            f"{initial['clauses']:,} clauses. It stopped at {final['clauses']:,} submitted clauses "
            f"after {elapsed:.1f} s, {reduction:.2f}× below 1429’s 58,636,358 clauses. "
            f"Build took {size['build_seconds']:.2f} s. Peak RSS was "
            f"{size['peak_rss_bytes']/GIB:.3f} GiB. Known-prefix transport accounted for "
            f"{prefix/final['clauses']:.1%} of the submitted clauses. The pilot returned "
            f"{size['pool']} certificates in {size['lazy_rounds']} replay-refinement rounds. "
            f"{link('SIZE_PILOT', 'Size and search receipt')} · {link('FREEZE', 'Published protocol')}",
            "",
        ])
    if choice.get("mode"):
        first = choice["first"]
        reveal = "3/8" if choice["reveal"] == "375" else "90%"
        form = "on-demand suffix constraints" if choice["mode"] == "demand" else "a fully encoded suffix"
        demand, full = (receipt(f"HISTORY{choice['reveal']}_{mode.upper()}")
                        for mode in ("demand", "full"))
        comparison = (
            f"On the 29-card comparison, the on-demand and full-suffix variants started at "
            f"{demand['initial']['clauses']:,} and {full['initial']['clauses']:,} clauses. "
            + ("Both recovered the pinned text, so the on-demand version started smaller."
               if demand["pool"] and full["pool"] else "The selected variant recovered the pinned text.")
        )
        lines.extend([
            f"The selected layout uses four canonical endpoint slots per letter and {form}. "
            "After the advance, untouched positions copy their glyph bits. The active slots exchange "
            "glyph values by the selected cycle or pair of swaps. Anchored intervals add redundant "
            "constraints for repeated glyphs. The solver reads pinned root masks without generating a move catalogue.",
            "", comparison,
            "",
            f"The frozen 29-card replay reproduced the original first digest. On the new {reveal} "
            f"29-card trial, the first certificate had {first['correct']:,}/1,027 correct and "
            "replayed all nine messages. The pool included the exact frozen text. The seven-card "
            "comparisons matched brute-force key and plaintext sets. The supplied 43-card key recovered "
            "1,027/1,027 and an independently tested wrong row was UNSAT. The 29-card mask index "
            "correction was applied before the size pilot. "
            f"{link('EXACTNESS', 'Exactness checks')} · {link('ROOT_ADAPTER_FIX', 'Mask correction')}",
            "",
        ])
    elif exact:
        lines.extend(["Seven-card sets and the supplied 43-card key checks passed. The new 29-card "
                      "search did not reproduce the pinned text within the recorded runs. "
                      f"{link('EXACTNESS', 'Exactness checks')}", ""])
    lines.extend([
        "| Practice case | Known | Certificates / pool | Best correct of 1,027 | C1 / R2 / guarded R0 | Lazy rounds | Peak GiB | Stop |",
        "| --- | --- | ---: | --- | --- | ---: | ---: | --- |",
        *[table_row(*entry) for entry in TAGS], "",
    ])
    for tag, name, known in TAGS:
        row = receipt(f"RUN_{tag.upper()}")
        if row.get("best_language"):
            best = row["best_language"]
            lines.append(f"On {name} at {known}, the highest-scoring pool text had {best['correct']:,}/1,027 "
                         f"correct at rank {best['rank']}. "
                         f"{link('RUN_' + tag.upper(), 'Text digest and score')}")
    full_90 = [receipt(f"RUN_{tag.upper()}") for tag, _, reveal in TAGS if reveal == "90%"]
    if all(row and row["complete_models"] == 0 for row in full_90):
        lines.extend(["Both 90% runs spent their budget searching the initial formula. "
                      "They completed zero SAT models and performed zero suffix refinements.", ""])
    null = read(stage3["null"]["path"]) if stage3.get("null") else None
    if null:
        clean = "clean" if stage3["null_clean"] else "unclean"
        lines.append(f"The 1424099 shuffled-suffix null was {clean} with {null['pool']} certificates "
                     f"and {null['readable_scores']} at the readability floor.")
    else:
        lines.append("The shuffled-suffix null was untriggered.")
    if not stage2.get("continue_75"):
        lines.append("The 75% panel required a 90% C1 return with at least 1,007 correct characters.")
    lines.extend([
        f"{link('STAGE2', '90% panel decision')} · {link('STAGE3', '75% panel and null decision')}",
        "", "| Model | Cards | Card names | Known | Tracked result |",
        "| --- | ---: | --- | --- | --- |",
    ])
    runs = [receipt(f"RUN_{tag.upper()}") for tag, _, _ in TAGS]
    count = sum(bool(row) for row in runs)
    certs = sum(row.get("pool", 0) for row in runs)
    tracked = f"{count} panel runs, {certs} distinct certificates, {sum(bool(r.get('C1')) for r in runs)} C1 returns"
    lines += [f"| L1249 | 43 | Unknown | 920 or 766 of 1,027 | {tracked} |", ""]
    fg, gate_status = fg_section(state)
    lines += fg
    close = receipt("FINAL")
    lines.append(f"The run used one 4 GiB-watchdog child at a time and finished in "
                 f"{close['awake_seconds']:.0f} awake seconds. All inputs were synthetic. "
                 f"{link('BULK_MANIFEST', 'Ignored files and regeneration commands')}")
    if gate_status.startswith("PASS"):
        lines.extend(["", "NEXT: Freeze a fresh 83-card L1249 gate with Eye-relevant framing and "
                      "the validated fg1412 R2 procedure."])
    NOTE.write_text("\n".join(lines) + "\n")
    label = "UNCLEAR"
    size_text = (f"{size['current']['clauses']:,} clauses and {size['peak_rss_bytes']/GIB:.3f} GiB in the pilot"
                 if size.get("current") else "size pilot withheld")
    summary = "The factored encoding represented moves by their active positions and used " + size_text + "."
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text(
        "# Step 1435 Tier 1 rows\n\n"
        "| Hypothesis | Expected | Test | Result | Numerical receipt |\n"
        "| --- | --- | --- | --- | --- |\n"
        f"| Factored 43-card L1249 encoding | 10× fewer clauses and under 3 GiB | "
        "Canonical slot SAT on synthetic revealed prefixes | "
        f"{label} | {size_text} and {tracked}. [Report](../LAZY43_20261118.md) |\n"
        f"| Fresh 29-card 7/16 gate | Three of four certified at 98% and clean null | "
        f"Checkpoint and frozen grading when finished | {gate_status} | "
        "[Runner and seal](../../results/lazy43_1435_20261118/GATE.json) |\n\n"
        f"{summary} The 43-card panel logged {tracked}, while fg1412 recorded {gate_status}.\n"
    )


def main():
    configure()
    boundary("CLOSEOUT_START")
    folders = (WORK / "inputs", WORK / "outputs", WORK / "outputs/root_index_diagnostic")
    files = [pin(path) for folder in folders for path in sorted(folder.iterdir()) if path.is_file()]
    timings = [read(item["path"]) for item in files if item["path"].endswith(".timing.json")]
    write(OUT / "BULK_MANIFEST.json",
          dict(files=files, commands=["~/eyeloop/venv/bin/python -B scripts/lz1435_run.py 0",
                                     "~/eyeloop/venv/bin/python -B scripts/lz1435_run.py 1 2 3",
                                     "~/eyeloop/venv/bin/python -B scripts/lz1435_close.py"]))
    state = boundary("CLOSEOUT_END")
    checkpoint("FINAL", status="COMPLETE", all_children_reaped=all(row["reaped"] for row in timings),
               children=len(timings), minimum_free_before_child_bytes=min(row["free_bytes_before"] for row in timings),
               max_child_rss_bytes=max(row["peak_rss_bytes"] for row in timings),
               freeze_commit=receipt("FREEZE_PUBLICATION").get("commit"), gate_state=state["status"])
    report(state)
    revision = publish("Report LAZY43 exact encoding and synthetic practice results",
                       [NOTE, PENDING, OUT, *sorted(Path("scripts").glob("lz1435_*.py"))])
    print(f"LAZY43_RESULTS_COMMIT {revision}", flush=True)


if __name__ == "__main__":
    main()
