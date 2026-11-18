"""Close out the W4 practice experiment and fold the shared research ledger."""
import json
import posixpath
import re

from wi1418_run import (
    CASES, HARD, OUT, PLANTS, RECEIPTS, ROOT, WORK, before, checkpoint, current_texts,
    elapsed, initialize, load, path_out, physical, pin,
)

NOTE = ROOT / "notes/W4INDEX_20261118.md"
LEDGER = ROOT / "notes/IDEAS.md"
HANDOFF = OUT / "HANDOFF.md"
RULES = ("R2", "R0_guard")
MARKER = "<!-- BEGIN_W4INDEX_1418 -->"


def readable_prefix():
    endpoint = path_out("en0_index_prefix")
    meta = endpoint.with_suffix(".json.certificates.jsonl")
    if not meta.is_file():
        return 0
    rows = [json.loads(line) for line in meta.read_text().splitlines()]
    packet = load(WORK / "inputs/en0_50.json")
    count = 0
    for row, witness in zip(rows, current_texts(endpoint), strict=True):
        if row["old4"] >= -2.46:
            assert len(physical(witness, packet)) == 1027
            count += 1
    return count


def results_label(row, rule):
    selected = row["selections"][rule]
    return "Abstain" if selected is None else str(selected["correct"])


def historical_table():
    old = {case: load(RECEIPTS / f"GRADE_{case}_50_{1800 if case == 'null' else 3600}.json")
           for case in CASES}
    return "\n".join(f"|{case}|{results_label(old[case], 'R2')}|{results_label(old[case], 'R0_guard')}|"
                     for case in CASES)


def make_handoff(main):
    freeze = load(OUT / "FREEZE.json")
    rule = "R2" if len(main["passing"]["R2"]) >= 3 else "guarded R0"
    tables = "\n".join(f"- {item['path'].rsplit('/', 1)[-1]} · `{item['sha256']}`"
                       for item in freeze["tables"])
    HANDOFF.write_text(f"""# Lane 3 handoff · fresh W4 at 50% known

The indexed decoder cleared the development benchmark under {rule}. Freeze {rule} as the primary rule before generating input. Run the other frozen rule as a secondary analysis and require both to abstain on the null. This handoff contains no packet.

## Decoder and grading

Use the indexed source SHA-256 `{freeze['source']['sha256']}` and the reference Mac binary SHA-256 `{freeze['binary']['sha256']}`. Rebuild with the three patches in order and the compiler flags in the receipts. Check the W4 catalogue and revealed branch prefixes before sealing. Use `--w4 --w4-index`, binary frequent branching, the 20,000-state beam and its 256 MiB frontier bound, and no truth tracker. [Freeze](FREEZE.json) · [Build and checks](STAGE1.json)

Use 3,600 awake seconds for **each** fresh plant and 1,800 for the matched null, with at most two workers. The uniform plant budget gives fresh cases the same search allowance without identifying an easy control ahead of time.

Use the published R2 top-20 consensus with 98% pairwise agreement to the selected text, and R0 top-S with the frozen strict margin and 1404 worst-message guard. Preserve stable encounter order on score ties and apply the −2.46 four-gram floor. Count a plant when the primary rule returns at least 1,007 of 1,027 correct characters and independent replay of both legal keys produces the same ciphertext in all nine messages. The gate needs three such plants and zero null certificates at the floor, with both rules abstaining. Grade only after all solver outputs are sealed. [R2 and R0](../multicert_1383_20261117/RULE_FREEZE.json) · [Guard](../guard38_1404_20261118/SELECTION.json)

{tables}

## Generation and sealing

- Reserve two new English works, two new Finnish works, and a fifth unused English work for the shuffled null. Use public-domain full editions. Pull the latest ledger and compare catalog IDs, normalized titles and title aliases, author aliases, edition and normalized-body hashes against prior source reservations, language-model training works, the current ledger and pending reservations. Audit the five choices against one another. Freeze the reservation inventory, edition hashes, dependency hashes, and independent source and key seeds before generating any text.
- Reuse the step 1321 source and W4 key laws. Use `tq1283_model.source` with the pinned normalization and synthetic template geometry, `hw1321_run.wkey` with the ordered W4 catalogue and legal per-reader rejection, and the step 1321 independent pull and push checks. For the null, set `shuffled=True` on the fifth work before drawing the same template. Use the same W4 key law with an independent seed. Predeclare seed handling for the generator's odd-row check and audit that its outcome does not influence case selection.
- Keep the nine lengths 98, 102, 117, 101, 136, 123, 118, 119, 113. Supply floor(length/2) positions from each start, 511 of 1,027 total. Use 29 cards, 27 symbols, readers floor(29*x/27), blank initial names, and reset per message. The legal letter-zero move is the identity. Use the same framing for the null.
- Put only encrypted practice inputs and pinned runtime assets in the solver intake. Keep evaluator answers outside it. Commit and push the freeze and input hash manifest before decoding. Seal all terminal outputs before answer reveal, then independently replay and grade. This handoff authorizes only preparation for a fresh synthetic gate.

[W4 generator](../../scripts/hw1321_run.py) · [Source generator](../../scripts/tq1283_model.py)
""")
    return checkpoint("STAGE4", status="HANDOFF_WRITTEN", handoff=pin(HANDOFF), primary=rule, packet_created=False)


def report():
    stage0 = load(OUT / "STAGE0.json")
    stage1 = load(OUT / "STAGE1.json")
    stage2 = load(OUT / "STAGE2.json")
    main = load(OUT / "STAGE3.json")
    profiles = stage1["profile"]
    exact = load(OUT / "STAGE1_EXACT.json")
    before("STAGE4_START", 120)
    handoff = make_handoff(main) if main["success"] else checkpoint(
        "STAGE4", status="WITHHELD", handoff=False, reason="Stage 3 success required.")
    readable = readable_prefix()
    before("REPORT_START", 100)

    pilot_go = stage2["status"] == "GO"
    rows = main["rows"]
    if pilot_go:
        counts = {rule: len(main["passing"][rule]) for rule in RULES}
        verdict = "W4 reached 3 of 4 at 50% known." if main["success"] else "W4 fell short of the 50% benchmark."
        result = f"R2 passed {counts['R2']}/4 and guarded R0 passed {counts['R0_guard']}/4."
        null = rows["null"]
        null_label = (f"The matched shuffle produced {null['certificates']:,} certificates, "
                      f"{null['floor_hits']:,} at the floor. R2 and guarded R0 "
                      f"{'both abstained' if all(null['selections'][rule] is None for rule in RULES) else 'did not both abstain'}.")
        budgets = f"3,600 s for fi0/en1, {rows['en0']['budget']:,} s for en0/fi1, 1,800 s for the shuffle"
        after = "The fresh-gate handoff was written." if main["success"] else "The fresh-gate handoff was withheld."
        next_task = ("Seal the fresh W4 gate on four alias-checked unused works and a matched shuffled control."
                     if main["success"] else
                     "Trace where the indexed half-known search spends its remaining expansions before testing a new queue order.")
    else:
        verdict = "The index fell short of the half-known practice benchmark."
        result = "The 600-second pilot failed its continuation rule on both stalled cases."
        null_label = "The current four-case grade and shuffle were skipped under the pilot rule."
        budgets = "300 s profiles and 600 s pilots for fi0/en1"
        after = "The fresh-gate handoff was withheld."
        next_task = ("Optimize exact composition checks, then repeat the matched 5,000-branch checks and half-known pilot."
                     if all(profiles[c]["indexed"]["path"]["composition_seconds"] >
                            profiles[c]["indexed"]["path"]["row_filter_seconds"] for c in profiles)
                     else "Profile the indexed row-support queries at equal branch counts, then test an exact reuse strategy on fi0 and en1.")

    lead = verdict + (" Readable synthetic English appeared in the fixed-prefix check." if readable else
                      " The supplied-row check recovered readable synthetic English.")
    tracker_row = (f"|2026-11-18 / 1418|W4, 29 cards, unknown names and rows, supplied readers, indexed|"
                   f"50% (511/1,027)|{result} {null_label}|{budgets}|")
    profile_lines = []
    for case, row in profiles.items():
        old, now, pilot = row["step1414"], row["indexed"], stage2["rows"][case]
        path, pace = now["path"], now["seconds"]
        profile_lines.append(
            f"|{case}|{old['nodes_per_second']:.1f} → {now['nodes_per_second']:.1f}|"
            f"{old['constraint_share']:.1%} → {now['constraint_share']:.1%}|"
            f"{path['row_filter_seconds']/pace:.1%} / {path['composition_seconds']/pace:.1%}|"
            f"{pilot['nodes_per_second']:.1f}, {pilot['speedup']:.2f}×|"
            f"{old['planted_depth']} → {pilot['path']['planted_expanded_depth']}|{pilot['certificates']:,}|")
    same_prefix = " · ".join(
        f"{case} {exact['prefixes'][case]['scan']['nodes_per_second']:.1f} → "
        f"{exact['prefixes'][case]['index']['nodes_per_second']:.1f}" for case in ("en0", "fi0"))
    fi0_equal = exact["prefixes"]["fi0"]
    scan_row = fi0_equal["scan"]["path"]["row_filter_seconds"]
    index_row = fi0_equal["index"]["path"]["row_filter_seconds"]
    optional = main.get("optional")
    if pilot_go:
        disposition = "\n".join(
            f"|{case}|{results_label(rows[case], 'R2')}|{results_label(rows[case], 'R0_guard')}|"
            f"{rows[case]['certificates']:,}|{rows[case]['floor_hits']:,}|" for case in CASES)
        grade_table = ("|50% case|R2 correct /1,027|Guarded R0 correct /1,027|Certificates|At floor|\n"
                       "|---|---:|---:|---:|---:|\n" + disposition)
        if optional:
            grade_table += (f"\n\nThe optional 75% fi0 run gave {optional['certificates']:,} certificates "
                            f"and selected {results_label(optional, 'R2')} / {results_label(optional, 'R0_guard')}.")
    else:
        grade_table = ("The archived step 1414 outcomes are shown for context. "
                       "The indexed final grades were skipped.\n\n"
                       "|50% case|1414 R2 correct /1,027|1414 guarded R0 correct /1,027|\n"
                       "|---|---:|---:|\n" + historical_table()
                       + "\n\nThe archived shuffle had 472 certificates and zero at the readability floor.")

    start = load(OUT / "START.json")
    NOTE.write_text(f"""# W4INDEX · step 1418

**{lead}** {result} {null_label} {after}

The catalogue matched all {stage0['rows']:,} rows. All 45 planted and shuffled messages independently re-encrypted. Index on and off matched 5,000 branch records on both en0 and fi0. The seven-card brute force agreed on {exact['toy']['keys']} keys and {exact['toy']['texts']} texts after {exact['toy']['checked']:,} trials. Supplied move rows gave 1,027/1,027 with names unknown and a legal wrong row was UNSAT. The index intersects source–destination masks, including fixed points, memoizes exact support and preserves catalogue order. [Pins](../results/w4index_1418_20261118/STAGE0.json) · [Exactness](../results/w4index_1418_20261118/STAGE1_EXACT.json)

|Case|Nodes/s, 1414 → 300 s indexed|Constraint share|Indexed row filter / composition|600 s pilot rate|Planted depth, 1414 → pilot|Pilot certificates|
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(profile_lines)}

The paired equal-prefix rates in nodes/s were {same_prefix}. At the same Finnish endpoint the indexed row filter used {index_row:.1f} s versus {scan_row:.1f} s for the scan, a {scan_row/index_row:.1f}× reduction. Composition checks account for the larger share in both indexed profiles. The first Finnish check ran out of validation time. The longer check matched at the requested fixed length. [Profile](../results/w4index_1418_20261118/STAGE1.json) · [Pilot](../results/w4index_1418_20261118/STAGE2.json)

{grade_table}

|Date / step|Model and settings|Known|Development result|Budget|
|---|---|---|---|---|
{tracker_row}

Started {start['start_utc'][11:19]} UTC with {start['initial_free_bytes']/2**30:.2f} GiB free. The work used revealed synthetic data and earns no fresh-gate credit. [Main decision](../results/w4index_1418_20261118/STAGE3.json) · [Handoff decision](../results/w4index_1418_20261118/STAGE4.json)

NEXT: {next_task}
""")
    daily = [
        "We indexed the legal card moves to make the practice search faster.",
        "The small puzzle and the branch-by-branch checks agreed with the original search.",
        "The practice decoder returned readable English in the branch-by-branch check." if readable else
        "The decoder recovered readable English when given the correct moves.",
        ("The half-known search cleared the practice benchmark and the shuffled control stayed unreadable."
         if main["success"] else
         "The half-known search still fell short of the practice benchmark."),
        ("Next we will prepare a fresh test with its answers sealed." if main["success"] else
         "Next we will measure where the search stalls after the faster move checks." if pilot_go else
         "Next we will speed up the checks that combine several card moves."),
    ]
    block = (
        "## Daily summary — November 18, 2026, step 1418\n\n" + "\n".join(daily) + "\n\n"
        + MARKER + "\n## Step 1418 — W4INDEX\n\n"
        "|Tier 1 ID|Hypothesis and test|Result|\n|---|---|---|\n"
        "|1418-EXACT|An index preserves the W4 move checks and search order on archived practice inputs.|"
        f"PASS. 5,000 branch records per case, {exact['toy']['keys']} exhaustive toy keys, "
        f"{exact['toy']['texts']} texts and exact all-nine replay with supplied moves.|\n"
        "|1418-PROFILE|Faster move checks advance the two stalled half-known branches.|"
        f"{'SIGNAL for practice search' if pilot_go else 'NOTHING at the continuation threshold'}. "
        f"600-second planted depths {stage2['rows']['fi0']['path']['planted_expanded_depth']} and "
        f"{stage2['rows']['en1']['path']['planted_expanded_depth']}.|\n"
        "|1418-MAIN|At least three of four half-known W4 plants pass under one frozen rule and the null abstains.|"
        f"{'PASS' if main['success'] else ('NOTHING' if pilot_go else 'SKIPPED')}. {result} {null_label}|\n\n"
        "|Date / step|Model and settings|Known|Development result|Budget|\n|---|---|---|---|---|\n"
        + tracker_row + "\n\n[Report](W4INDEX_20261118.md) · [Receipts](../results/w4index_1418_20261118/)\n\n"
        "<!-- END_W4INDEX_1418 -->\n\n"
    )
    checkpoint("RESULT_SUMMARY", readable_prefix_count=readable, main_success=main["success"],
               handoff=handoff["handoff"], pilot=stage2["status"], next_task=next_task,
               tracked_number=tracker_row, ledger_block=block)


def fold():
    ledger = LEDGER.read_text()
    if MARKER not in ledger:
        ledger = load(OUT / "RESULT_SUMMARY.json")["ledger_block"] + ledger
    record = OUT / "PENDING_FOLD.json"
    previous = load(record)["items"] if record.exists() else []
    archive = WORK / "pending"
    archive.mkdir(exist_ok=True)
    pending = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        spec = pin(path)
        body = path.read_text().strip()
        def relocate(match):
            target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
            return "](" + posixpath.relpath(target, "notes") + ")"
        body = re.sub(r"\]\((\.\./[^)]+)\)", relocate, body)
        marker = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"
        if marker not in ledger:
            ledger += "\n\n" + marker + "\n" + body + "\n"
        saved = archive / (path.stem + "_" + spec["sha256"][:12] + ".md")
        saved.write_bytes(path.read_bytes())
        pending.append((path, dict(source=spec, archive=pin(saved))))
    LEDGER.write_text(ledger)
    for path, _ in pending:
        path.unlink()
    checkpoint("PENDING_FOLD", items=previous + [item for _, item in pending])


def bulk():
    primary = load(OUT / "RESULT_SUMMARY.json")
    filenames = ["baseline", "catalogue29.txt", "fast.cpp", "indexed", "indexed.cpp", "refill.cpp"]
    paths = [WORK / name for name in filenames]
    paths += [file for folder in ("inputs", "tables", "outputs", "pending")
              for file in sorted((WORK / folder).iterdir()) if file.is_file()]
    commands = [f"/Users/vycdev/eyeloop/venv/bin/python -B scripts/wi1418_run.py {stage}"
                for stage in ("stage0", "stage1", "freeze", "stage2")]
    commands.insert(3, "Commit and push FREEZE.json together with the WI1418 sources and receipts.")
    if primary["pilot"] == "GO":
        commands.append("/Users/vycdev/eyeloop/venv/bin/python -B scripts/wi1418_run.py stage3")
    checkpoint("BULK_MANIFEST", files=[pin(path) for path in paths],
               regeneration=commands, solver_seed=1377001,
               dependencies=["Apple Silicon macOS clang++", "Python 3.12 with NumPy",
                             "read-only revealed step 1414 practice inputs, tables and traces"],
               time_capped_trajectory="Elapsed time and the cap endpoint can vary under load.")


def close():
    report()
    fold()
    bulk()
    checkpoint("RESEARCH_COMPLETE", within_awake_cap=elapsed() < HARD, note=pin(NOTE))


if __name__ == "__main__":
    import sys
    initialize()
    {"close": close, "fold": fold, "bulk": bulk}[sys.argv[1]]()
