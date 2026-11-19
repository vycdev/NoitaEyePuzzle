"""Write the compact W4CLAUSE report, ledger handoff and bulk manifest."""
from pathlib import Path

from sc1409_replay_io import pin, read, write
from w4c1471_run import commit_paths
from w4c1471_watch import GIB, OUT, WORK, checkpoint, setup

REPORT = Path("notes/W4CLAUSE_20261119.md")
PENDING = Path("notes/pending/step1471_IDEAS_ROWS.md")


def receipt(name):
    path = OUT / f"{name}.json"
    return read(path) if path.exists() else {}


def reference(label, name, folder=".."):
    return f"[{label}]({folder}/{OUT}/{name}.json)"


def gib(n):
    return f"{n / GIB:.3f}"


def present(n):
    return "—" if n is None else f"{n:,}"


def table(rows):
    lines = [
        "| Case | Stop / miss | Certs / distinct keys | Best / C1 (of 1,027) | Peak GiB |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for name, row in rows.items():
        c1 = "abstain" if row["C1"] is None else present(row["C1"]["correct"])
        stop = row["timing"]["watchdog"] or row["status"]
        if row["miss"]:
            stop += f' / {row["miss"]}'
        lines.append(f'| {name.removeprefix("pilot_").removeprefix("panel_")} | {stop} | '
                     f'{row["certificates"]} / {row["distinct_legal_keys"]} | '
                     f'{present(row["best_correct"])} / {c1} | {gib(row["timing"]["peak_rss_bytes"])} |')
    return "\n".join(lines)


def close():
    setup()
    start, replay, stage1, pilot, panel = [receipt(name) for name in
                                             ("START", "STAGE0", "STAGE1", "STAGE2", "STAGE3")]
    assert replay and stage1 and pilot
    tests = stage1["results"]["checks"]
    profile = tests["load_profile"]
    pilot_rows, panel_rows = pilot["cases"], panel.get("cases", {})
    pilot_pass, pilot_certs = sum(r["pass_98"] for r in pilot_rows.values()), sum(
        r["certificates"] for r in pilot_rows.values())
    readable = sum(r["old4_at_or_above_floor"] for r in [*pilot_rows.values(), *panel_rows.values()])
    if panel:
        summary = (f'The fresh W4 panel passed {panel["passes"]}/4 at 449/1,027 known. '
                   f'The matched null {"produced zero certificates" if panel["null_clean"] else "did not meet the clean-null rule"}.')
        nxt = ("Freeze and run a sealed W4 7/16 recovery gate with fresh balanced plants and matched nulls."
               if panel["handoff"] else
               "Profile the first fresh W4 miss to locate the constraint or language-selection bottleneck at 7/16.")
    elif not pilot["panel_authorized"]:
        summary = (f'The two half-known W4 pilots produced {pilot_certs:,} legal certificates and '
                   f'{pilot_pass}/2 qualifying C1 returns. The fresh 7/16 panel was conditional on the pilot.')
        if any(r["miss"] == "selection-limited" for r in pilot_rows.values()):
            nxt = "Compare frozen C1 against the certified W4 alternatives on the opened 50%-known practice cases."
        else:
            nxt = ("Test exact per-letter W4 row selectors with arc channeling in the clause engine "
                   "on opened fi0 and en1 at 50% known.")
    else:
        blocker = receipt("STAGE3_BLOCKER")
        assert blocker, "Missing panel result or external blocker"
        summary = f'The half-known pilot passed the launch rule. The fresh panel stopped at {blocker["reason"]}.'
        nxt = "Resolve the recorded panel blocker and run the frozen W4 7/16 practice panel."

    known = "449/1,027" if panel else "511/1,027"
    before = profile["counts"]
    toys = tests["toys"]["cases"]
    max_legacy_peak = max(replay["child"]["peak_rss_bytes"], stage1["results"]["replay"]["child"]["peak_rss_bytes"])
    lines = [
        "# W4CLAUSE · step 1471",
        "",
        f'**Readable synthetic text returned on the opened L1249 replay. {summary}**',
        "",
        f'W4 emitted {readable:,} certificates at or above the frozen readability floor across the tested searches. '
        f'C1 used the same language tables, top-20 agreement, margin and worst-message guard. '
        f'The 98% threshold was 1,007/1,027. Each counted key passed all nine ciphertexts in both replay directions.',
        "",
        "## Encoding and controls",
        "",
        f'The pinned L1249 engine and W4 dispatcher in L1249 mode each reproduced all 400 ordered certificate texts '
        f'byte for byte. C1 returned 1,027/1,027 and all 3,600 message replays passed per run. '
        f'The larger peak was {gib(max_legacy_peak)} GiB. '
        f'The pinned 1414 generator also rebuilt the opened English W4 packet from its original source and seed. '
        f'{reference("Replay", "STAGE0")} · {reference("Generator", "STAGE0_W4_GENERATOR")}',
        "",
        "The W4 engine stores each shared letter move as up to three swaps, padded with identity swaps. "
        "Active upper endpoints increase. The largest moved site and the current position of its value "
        "identify the final swap, then reversing it recovers the preceding factors. A cardinality constraint "
        "on the composed row limits movement to four sites. Every W4 row admits this representation. "
        f'The first SAT oracle caught an endpoint-order sign reversal, corrected before the freeze. '
        f'{reference("Correction", "STAGE1_ORDER_FIX")}',
        "",
        f'The seven-card SAT enumeration matched all 407 catalogue moves with unique factors. '
        f'The 29-card count matched all 221,474 rows in the pinned catalogue, with 1 identity, 406 swaps, '
        f'7,308 triangles and 213,759 four-site moves. All {len(toys)} seven-card toys matched '
        f'{sum(row["keys"] for row in toys):,} brute-force legal keys and '
        f'{sum(row["texts"] for row in toys):,} case-level distinct texts. '
        f'With all move rows supplied and names free, the 1414 English plant returned 1,027/1,027, '
        f'and replacing one row with a different legal row gave UNSAT. '
        f'{reference("Exactness and freeze", "STAGE1")}',
        "",
        f'The 449-known W4 load probe emitted {before["clauses"]:,} clauses, '
        f'{before["variables"]:,} variables and {before["literals"]:,} literals. '
        f'Loaded RSS was {gib(profile["rss_bytes"])} GiB and the probe peaked at '
        f'{gib(profile["child"]["peak_rss_bytes"])} GiB. '
        f'{reference("Formula breakdown", "CHECK_LOAD_PROFILE")}',
        "",
        "## Recovery",
        "",
        "Opened 1414 fi0 and en1 had 511 known characters. Each call had 1,200 measured awake seconds and a 400-text cap.",
        "",
        table(pilot_rows),
        "",
        reference("Pilot checks and per-case timing", "STAGE2"),
        "",
    ]
    if panel:
        lines += [
            "Fresh panel at 449 known characters. The four prior-checked books supplied two English and two "
            "Finnish plants. The input seal records 36 planted round trips and nine reversible null shuffles.",
            "", table(panel_rows), "", reference("Fresh panel and null", "STAGE3"),
            reference("Input commitments", "PANEL_INPUT_SEAL"), "",
        ]
    elif not pilot["panel_authorized"]:
        lines += ["The pilot stop rule ended the experiment before fresh plants or a matched null were generated.", ""]
    if panel.get("handoff"):
        lines += [
            "For a sealed gate, commit a fresh independent source/seed schedule and freeze this engine, "
            "reader framing, C1, null, budget and threshold. Keep answers separate, seal outputs before reveal "
            "and require three exact nine-message legal replays with 1,007 or more correct characters and a clean null.",
            "",
        ]
    end = checkpoint("CLOSEOUT", status="COMPLETE", panel=panel.get("status", "NOT_RUN"),
                     pilot_go=pilot["panel_authorized"], next=nxt, no_eye_input=True)
    lines += [
        f'The run started at {start["utc"]} with {gib(start["free_kib"] * 1024)} GiB free. '
        f'Research and reporting took {end["awake_seconds"] / 60:.1f} measured awake minutes. '
        f'Solver children used the 4 GiB watchdog and the 6 GiB launch disk floor. '
        f'{reference("Bulk hashes", "BULK_MANIFEST")}',
        "",
        "NEXT: " + nxt,
    ]
    REPORT.write_text("\n".join(lines) + "\n")

    verdict = (f'{panel["passes"]}/4 fresh C1 passes' if panel else
               f'{pilot_pass}/2 qualifying C1 returns, {pilot_certs:,} certificates')
    PENDING.write_text(
        "# Step 1471 pending Tier 1 row\n\n"
        f"The compact W4 engine matched the legal move catalogue and all {len(toys)} brute-force toy puzzles. "
        f"{summary.split('. ')[0].rstrip('.')}."
        "\n\n| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |\n"
        "| --- | ---: | ---: | --- | --- | --- | --- |\n"
        f"| 2026-11-19 | 1471 | 1 | W4, 29 cards, names unknown, floor readers supplied, {known} known. "
        f"Exact compact clauses with frozen C1. | {verdict}. | 1,200 s and 400 texts per case, "
        "4 GiB watchdog. | [W4CLAUSE](../W4CLAUSE_20261119.md) |\n"
    )
    bulk = sorted(path for path in WORK.rglob("*") if path.is_file()
                  and "cache" not in path.parts and "tmp" not in path.parts)
    write(OUT / "BULK_MANIFEST.json", dict(
        artifacts=[pin(path) for path in bulk], mode="Synthetic puzzle runs",
        regeneration="Run scripts/w4c1471_run.py stage0, stage1 and stage2 from the repository root. "
        "Stage3 requires a passing pilot. Use the pinned Python and upstream opened bulk from the input receipts.",
    ))
    commit_paths("Report W4 compact clause practice results", [REPORT, PENDING, OUT])
    print("NEXT: " + nxt, flush=True)


if __name__ == "__main__":
    close()
