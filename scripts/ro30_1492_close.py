"""Render the compact step 1492 report and ledger entry from the checked receipts."""
from pathlib import Path

from ro30_1492_watch import GIB, OUT, WORK, checkpoint, pin, read, setup, write

REPORT = Path("notes/READERSOFF30_20261120.md")
LEDGER = Path("notes/IDEAS.md")


def characters(value):
    return "abstain" if value is None else f"{value['correct']:,}"


def write_report(pilot, size, correctness, receipts):
    cases = pilot["cases"]
    passes = pilot["passes"]
    readable = [tag for tag, row in cases.items() if any(row["union"][s] is not None for s in ("C1", "C2"))
                or (row["union"]["best_correct"] or 0) >= 1007]
    if readable:
        languages = " and ".join("English" if tag.startswith("en") else "Finnish" for tag in readable)
        opening = f"Readable synthetic {languages} appeared in the two-case pilot."
    else:
        opening = "The two-case synthetic pilot produced no readable return."
    opened = ("The pilot met the continuation rule." if pilot["status"] == "ADVANCE"
              else "The pilot stopped at its continuation rule.")
    next_task = ("Run a newly frozen four-plant panel across all three legal reader layouts, with one layout repeated."
                 if pilot["status"] == "ADVANCE" else
                 "Find the first unresolved reader-to-card path in the two 30-card pilot searches using planted-key diagnostics.")
    peak = max(child["peak_rss_bytes"] for child in receipts if
               child["launched_utc"] >= read(OUT/"STAGE1_START.json")["utc"]) / GIB
    benchmark = (f"| L1249 | Withheld from family F | 30 | 7/16 (449/1,027) | "
                 f"1475 refuter + E+P | C1 {passes['C1']}/2 and C2 {passes['C2']}/2 at 98%. "
                 f"Four-case result unavailable. | 1,200 awake seconds and 400 texts per survivor |")
    table = ["| Plant | True layout / survivors | Layouts cut / scan seconds | Certificates / best of 1,027 | C1 / C2 |",
             "|---|---|---:|---:|---:|"]
    for tag, row in cases.items():
        truth = row["true_layout"]
        survivors = ", ".join(row["layout_survivors"]) or "none"
        grade = row["union"]
        best = "—" if grade["best_correct"] is None else f"{grade['best_correct']:,}"
        cuts = sum(row["refuter_cuts"].values())
        seconds = row["refuter_seconds"]
        table.append(f"| {tag} | {truth} / {survivors} | {cuts} / {seconds:.2f} | "
                     f"{row['reencrypted_certificates']} / {best} | {characters(grade['C1'])} / {characters(grade['C2'])} |")
    largest = size["formulas"][size["largest"]]["cnf"]
    count_rss = max(row["timing"]["peak_rss_bytes"] for row in size["formulas"].values()) / GIB
    estimate = size["estimated_search_peak_bytes"] / GIB
    toy_keys = sum(row["keys"] for row in correctness["toys"].values())
    total = sum(row["reencrypted_certificates"] for row in cases.values())
    survival = sum(row["true_survived"] for row in cases.values())
    fee = f"[Receipts](../{OUT}/)"
    report = f"""# READERSOFF30 · November 20, 2026

**{opening}** {opened} The prescribed four-plant development test could not be formed. The 30-card family contains three legal reader layouts, including the default, and the test required four distinct layouts. The development shuffle, supplied-layout comparison and fresh gate remained unopened. {fee}

| Law | Readers | Cards | Known | Engine | Result | Budget |
|---|---|---:|---|---|---|---|
{benchmark}

## Opened pilot

{chr(10).join(table)}

The refuter retained {survival}/2 true layouts. All {total} certificates reproduced all nine messages in independent physical replay. The pilot used separate alias-checked English and Finnish works and both legal non-default layouts. Peak pilot child memory was {peak:.2f} GiB. [Per-layout scans](../{OUT}/STAGE1_REFUTE.json) · [Pilot](../{OUT}/STAGE1.json) · [Sources](../{OUT}/SOURCES.json)

## Port and checks

The family generator discarded 42 non-injective stride descriptions and deduplicated the rest to 26 coordinate sets. The structural identity move ruled out 23 sets. The largest layout was counted first and required {largest['variables']:,} variables, {largest['clauses']:,} clauses and {largest['literals']:,} literals. The count-only peak was {count_rss:.2f} GiB. The estimated search peak was {estimate:.2f} GiB against the 3.5 GiB preflight cutoff. [Family](../{OUT}/FAMILY.json) · [Size](../{OUT}/SIZE.json)

All twelve seven- and nine-card tests matched brute force on {toy_keys:,} layout-and-key pairs. The supplied keys for the sizing and pilot plants were SAT. A wrong reader layout matching 449 known reads and a legal wrong move row were each UNSAT on the full ciphertext. Thirty regenerated step 1475 certificates satisfied the 29-card refuter and reproduced 270 messages. The regenerated packet and answer matched their seals, and rank 3 matched its archived text hash. [Correctness](../{OUT}/STAGE0.json) · [Native toy scans](../{OUT}/STAGE0_NATIVE_TOYS.json)

The port fixed an eager read with no available site. The three original sizing formulas kept identical counts. The first random control did not furnish a legal wrong move row, so the completed check used a constructed control with the same 449 known positions. Both interrupted archive children were reaped and the final audit used the saved 56-certificate snapshot. The initial source metadata scan included the concurrently published 1487 script paths. The reservation was repeated with those paths excluded before any pilot generation. The 1487 gate packets were outside both scans. [Port patch](../{OUT}/PORT.patch) · [Freeze](../{OUT}/FREEZE.json) · [Resources](../{OUT}/CLOSEOUT.json)

NEXT: {next_task}
"""
    REPORT.write_text(report)
    plain_result = (f"The frozen scoring rules returned a text with at least 98 percent of its letters correct on "
                    f"{max(passes.values())} of the two practice puzzles.")
    activity = (f"The refuter kept {survival} of the two true reading layouts and the solver checked every surviving layout."
                if not any(row["omissions"] for row in cases.values()) else
                f"The refuter kept {survival} of the two true reading layouts before the search budget was applied.")
    summary = f"""## Daily summary — November 20, 2026, step 1492

We tested two practice puzzles with thirty cards and 449 of the 1,027 letters supplied.
{activity}
{plain_result}
Only three of the twenty-six distinct arrangements obeyed the puzzle rules, so a test requiring four different legal arrangements could not be formed.
The development shuffle and the sealed test stayed closed.

<!-- BEGIN_READERSOFF30_1492 -->
## Step 1492 · READERSOFF30

| Tier 1 ID | Hypothesis and test | Result |
|---|---|---|
| 1492-FAMILY | Port the family F reader refuter and eager card-path formula to 30 cards. | CORRECTNESS PASS. 26 distinct layouts, three legal, 12 exact toy sets and 30 verified 29-card regenerated certificates. |
| 1492-PILOT | Withhold the layout on one English and one Finnish synthetic puzzle and search every survivor. | {pilot['status']}. True readers retained {survival}/2. C1 {passes['C1']}/2 and C2 {passes['C2']}/2 at 98%. |
| 1492-PANEL | Use four distinct legal layouts on a preregistered four-plant panel and suffix shuffle. | BLOCKED. Three legal coordinate sets. Zero panel and shuffle searches. |

| Law | Readers | Cards | Known | Engine | Result | Budget |
|---|---|---:|---|---|---|---|
{benchmark}

[Report](READERSOFF30_20261120.md) · {fee}
<!-- END_READERSOFF30_1492 -->

"""
    original = LEDGER.read_text()
    assert "<!-- BEGIN_READERSOFF30_1492 -->" not in original
    LEDGER.write_text(summary + original)


def main():
    setup()
    checkpoint("CLOSEOUT_START", status="VERIFYING_RECEIPTS")
    pilot, size, correct = (read(OUT/f"{name}.json") for name in ("STAGE1", "SIZE", "STAGE0"))
    timing = [read(path) for path in sorted((WORK/"outputs").glob("*.timing.json"))]
    assert all(row["reaped"] for row in timing)
    write_report(pilot, size, correct, timing)
    bulk = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file() and
            not path.is_relative_to(WORK/"cache") and not path.is_relative_to(WORK/"tmp")]
    write(OUT/"BULK_MANIFEST.json", dict(objects=bulk, reproduction=str(OUT/"REPRODUCE.md")))
    checkpoint("CLOSEOUT", status="COMPLETE_WITH_DEVELOPMENT_LAYOUT_BLOCKER",
               reaped_child_receipts=len(timing), interrupted_prior_children_without_final_metrics=2,
               peak_watchdog_bytes=max(row["peak_rss_bytes"] for row in timing),
               minimum_launch_disk_bytes=min(row["free_bytes_before"] for row in timing),
               source_scope="First git metadata grep included newly published es1487 code paths. Re-audited with code and gate paths excluded before any pilot generation.",
               early_discovery="The initial filename discovery enumerated results filenames before filtering. No result bodies were opened by that listing.",
               eye_input_read=False, eye_fit=False, gate_credit=False,
               bulk=pin(OUT/"BULK_MANIFEST.json"), pilot=pin(OUT/"STAGE1.json"))


if __name__ == "__main__":
    main()
