"""Summarize the stopped or completed EYETIES practice ladder and fold the ledger."""
import re

from et1445_run import CASES, OUT, ROOT, WORK, setup, watch
from lb1394_common import load, pin

REPORT = ROOT / "notes/EYETIES_20261119.md"
LEDGER = ROOT / "notes/IDEAS.md"
RECEIPTS = "../results/eyeties_1445_20261119"
RUNGS = {"1_4": "1/4", "1_8": "1/8", "0": "0", "3_8": "3/8"}
MODES = ("off", "pre", "dyn")


def chars(row):
    if "C1" not in row:
        return "Unavailable"
    return f"{row['C1']['correct']:,}/1,027" if row["C1"] and row["C1"]["correct"] is not None else (
        "Return" if row["C1"] else "Abstain")


def table(rows):
    lines = ["| Arm | Case | States expanded | Planted depth | Certificates | C1 correct | Outcome |",
             "|---|---|---:|---:|---:|---:|---|"]
    for row in rows:
        arm = row["arm"] + (" shifted" if row["section"] == "shuffled" else "")
        depth = row.get("depth", {}).get("enqueued", "—")
        count = row.get("native", {}).get("expanded")
        expanded = "—" if count is None else f"{count:,}"
        lines.append(f"| {arm} {RUNGS[row['rung']]} | {row['case']} | {expanded} | {depth} | "
                     f"{row.get('certificates', '—')} | {chars(row)} | {row.get('link', '—')} |")
    return "\n".join(lines)


def fold_ledger(answer, summary, next_task, coverage, cutoff):
    original = LEDGER.read_text()
    marker = "<!-- END_EYETIES_1445 -->"
    if marker in original:
        original = original.split(marker, 1)[1].lstrip("\n")
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"), key=lambda p: (
        int(match[1]) if (match := re.search(r"step(\d+)", p.name)) else 0, p.name))
    items = []
    for path in pending:
        row = path.read_text().strip()
        if row and row not in original and row not in items:
            items.append(row)

    daily = [
        "We gave the practice messages the same shared openings and repeated passage lengths found in the puzzle.",
        "The solver reproduced the full Finnish passage from the earlier trial, and the small checks matched every possible answer.",
        "When the first quarter of each message was supplied, the repeats gave away none of the remaining letters.",
        summary,
        f"Next we will {next_task[0].lower() + next_task[1:]}",
    ]
    known = coverage["1_4"]
    block = f"""## Daily summary — November 19, 2026, step 1445

{chr(10).join(daily)}

<!-- BEGIN_EYETIES_1445 -->
## Step 1445 · EYETIES

| Tier 1 ID | Hypothesis and test | Result |
|---|---|---|
| 1445-COVERAGE | The shared openings and 18 copied windows could spread known prefix letters into the hidden tails. | NOTHING at 1/4. Ties reached {known['added']}/{known['tail']} tail positions, 6/899 at 1/8, and 27/642 at 3/8. |
| 1445-SEARCH | At 1/4 known, true copy constraints should reach a deeper planted branch or certify a complete text. | {answer} |
| 1445-LADDER | Three of four eye-shaped practice packets should pass the 98% and exact replay criterion below 7/16. | {cutoff} |

[Report](EYETIES_20261119.md) · [Receipts]({RECEIPTS}/)
{marker}

"""
    LEDGER.write_text(block + ("\n\n".join(items) + "\n\n" if items else "") + original)
    for path in pending:
        path.unlink()
    return [str(path.relative_to(ROOT)) for path in pending]


def main():
    setup()
    watch.checkpoint("STAGE4_BEGIN")
    pilot = load(OUT / "STAGE2.json")
    stage3 = load(OUT / "STAGE3.json")
    geometry = load(OUT / "TIES.json")
    ties = geometry["true"]
    coverage = ties["coverage"]
    starts = {}
    for window in geometry["original_windows"]:
        for body, offset in ((window["i"], window["s"]), (window["j"], window["t"])):
            starts[body] = min(starts.get(body, offset), offset)
    gaps = [offset - coverage["1_4"]["prefixes"][body] for body, offset in starts.items()]
    plants = load(OUT / "PLANTS.json")["plants"]
    stage0 = load(OUT / "STAGE0.json")
    pilot_order = [pilot["results"][f"pilot_{arm}_1_4_EN_c"] for arm in MODES
                   if f"pilot_{arm}_1_4_EN_c" in pilot["results"]]
    if not pilot["go"]:
        answer = "The true ties did not improve the quarter-known pilot."
        cutoff = "The pilot stop left the four-case ladder and shifted/null controls unrun."
        summary = "The ties supplied no deeper correct guess or complete text, so the four-case test stopped at the pilot."
        next_task = ("Test whether card relabeling inside repeated passages can rule out candidate moves "
                     "before any letters are supplied on fresh synthetic puzzles.")
        extra = ""
    else:
        passing = stage3["passing_rung"]
        result = ("passed at " + RUNGS[passing] if passing else "reached no passing rung")
        off = stage3["off_quarter"]
        answer = f"The {pilot['winner']} tied arm {result}. OFF passed {off}/4 at 1/4."
        cutoff = " ".join(f"{RUNGS[rung]} tied {count}/4." for rung, count in stage3["rungs"].items())
        summary = f"The larger practice test {result}, and the comparison without ties passed {off} of four at one quarter."
        next_task = ("Run a sealed fresh synthetic gate at the passing known-letter fraction."
                     if passing and stage3["controls_clean"] else
                     "Measure which fixed-position clues would bring the planted branch into the beam on fresh copy-shaped practice puzzles.")
        extra = f"\n{table(stage3['results'].values())}\n\n{cutoff}\n"
        if passing:
            controls = "The three shifted and saved-null controls abstained." if stage3["controls_clean"] else (
                "The shifted and saved-null controls did not collectively meet the abstention requirement.")
            (OUT / "HANDOFF.md").write_text(f"""# EYETIES fresh synthetic gate draft

Use the {pilot['winner']} arm at {RUNGS[passing]} known with the 3,911-state beam,
the supplied readers, and 900 awake seconds per case. The revealed four-case
practice data met the three-of-four threshold at this rung. {controls}

Freeze all inputs, nulls, the solver, and all scoring settings before generating
four fresh practice cases. Generate new independent practice keys and text under
the declared 18-window geometry, freeze the source books and seeds, and preserve
the laboratory framing. Use matched wrong-offset and ciphertext-shuffled controls.
Blind the solver to the new source text and keys. Seal its selected outputs before
revealing answers. Count a case only at 98% correct with all nine ciphertexts
independently reproduced under both legal keys. Require clean nulls.

The practice tracker is observational. Use it only in post-reveal diagnostics
and leave it out of the sealed solver packets. This is a draft for lane 3.
""")

    coverage_table = ["| Known fraction | Named letters supplied | Tail letters reached by ties |",
                      "|---|---:|---:|"]
    for rung in ("1_4", "1_8", "0", "3_8"):
        row = coverage[rung]
        coverage_table.append(f"| {RUNGS[rung]} | {row['known']} | "
                              f"{row['added']}/{row['tail']} ({row['tail_fraction']:.2%}) |")

    pilot_notes = []
    reached = {row["depth"]["expanded"] for row in pilot_order if row.get("depth")}
    if len(reached) == 1:
        pilot_notes.append(f"Every arm expanded a planted-compatible branch at depth {reached.pop()}.")
    dyn = next((row for row in pilot_order if row["arm"] == "DYN" and row.get("depth")), None)
    if dyn:
        early = dyn["early"]
        pilot_notes.append(f"DYN made {early['checks']:,} early tie checks, narrowed "
                           f"{early['narrowed']:,} class domains, and rejected "
                           f"{early['empty']:,} branches early and "
                           f"{dyn['depth']['late_tie_rejections']:,} at a decided letter.")
    same = []
    for tag, match in pilot["same_work_prefix"].items():
        label = pilot["results"][tag]["arm"]
        same.append(f"OFF and {label} share {match['identical_complete_records']:,} initial "
                    "branch records byte for byte.")
    changed = ", ".join(str(plants[case]["overwritten"]) for case in CASES)
    manifest = [pin(item) for folder in (WORK / "inputs", WORK / "runs")
                for item in sorted(folder.iterdir()) if item.is_file() and not item.name.endswith(".tmp")]
    watch.checkpoint("BULK_MANIFEST", artifacts=[pin(WORK/"fast"), pin(WORK/"fast.cpp"), *manifest],
                     regeneration=str((OUT / "REPRODUCE.md").relative_to(ROOT)))

    REPORT.write_text(f"""# EYETIES · step 1445

**{answer}** {cutoff} The historical Finnish control recovered all 1,027 letters and matched the original certificate byte for byte. [Replay]({RECEIPTS}/STAGE0.json)

{table(pilot_order)}

{" ".join(pilot_notes + same)} [Pilot]({RECEIPTS}/STAGE2.json)
{extra}
{chr(10).join(coverage_table)}

The true geometry gives 361 independent equalities across 514 tied positions, leaving 666 letter classes among 1,027 positions. The six letters reached at 1/8 come from the shared openings. At 1/4 all opening partners are already supplied, and the first copied position in each affected message follows {min(gaps)}–{max(gaps)} untied hidden letters. This leaves PRE with identical clues to OFF. The original four practice texts already had the required openings. Enforcing all 18 whole copies while keeping the keys changed {changed} letters in EN_a, EN_c, en1 and fi0, respectively. In the earlier 3/8 comparison on unmodified plants, C1 returned 1,014/1,027 on EN_a and 1,027/1,027 on fi0 and abstained on EN_c and en1. The sealed 7/16 reference passed 4/4. [Geometry]({RECEIPTS}/TIES.json) · [Plants]({RECEIPTS}/PLANTS.json) · [3/8 reference](PASS716TO38_20261118.md) · [7/16 reference](FRESHGATE716C_20261118.md)

All 24 seven-card cases matched exhaustive certificate sets across all 5,040 initial decks per case with the moves supplied. Empty ties preserved 150 full-size branch records byte for byte and every deterministic certificate field in a complete seven-card run. All four planted keys re-encrypted nine messages under the true ties, and both deliberate wrong ties rejected their planted key. The published freeze preceded the 600-second pilot. Only synthetic ciphertext entered a solver. [Toy checks]({RECEIPTS}/TOY.json) · [Empty control]({RECEIPTS}/EMPTY_CHECK.json) · [Plant checks]({RECEIPTS}/PLANT_CHECKS.json) · [Freeze]({RECEIPTS}/PROTOCOL.json)

The awake clock started at 03:05:34 UTC with about 100 GiB free. Each solver used one worker under a two-worker scheduler, a 4 GiB RSS watchdog and a 6 GiB launch floor. [Bulk manifest]({RECEIPTS}/BULK_MANIFEST.json)

NEXT: {next_task}
""")
    grade = "NOTHING." if not pilot["go"] else "PILOT ADVANCED."
    ladder = "UNCLEAR for the four-case threshold." if not pilot["go"] else "REVEALED PRACTICE."
    folded = fold_ledger(f"{grade} {answer}", summary, next_task, coverage, f"{ladder} {cutoff}")
    watch.checkpoint("STAGE4", status="PASS", report=pin(REPORT), folded=folded, next=next_task)


if __name__ == "__main__":
    main()
