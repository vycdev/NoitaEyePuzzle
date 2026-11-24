"""Publish the opened puzzle result, retained artifacts and the shared ledger."""

from pathlib import Path
import shutil
import subprocess
import sys

from fp1737_checks import OUT, WORK, checkpoint, deadline
from ft1578_runtime import ROOT, awake, environment, pin, read
from se1731_panel import checked, git, publish

REPORT = ROOT / "notes/FASTPROP83_20261124.md"
LEDGER = ROOT / "notes/IDEAS.md"
STAGE = "../results/fastprop83_1737_20261124/"


def verdict(reads, stage1, stage2):
    plants = {tag: row for tag, row in reads.items() if not tag.endswith("-shuffle")}
    qualified = sum(row.get("qualifies", False) for row in plants.values())
    certified = [tag for tag, row in plants.items() if row["witness"]]
    if certified:
        opening = f"Readable synthetic text appeared in {', '.join(certified)}. "
    else:
        opening = "The full reader returned no readable synthetic text. "
    if stage2["status"] == "TIME_LIMIT":
        opening += f"The session completed {len(reads)} of its 3 full reads."
    else:
        opening += f"{qualified} of 2 opened plants met the 1,007-letter replay threshold."
    misses = [row["oracle"] for row in plants.values() if "oracle" in row]
    if misses and any(row["wrong_reset_names"] for row in misses):
        next_task = ("Test an answer-free reset-name repair on fresh opened 83-card plants "
                     "with 840 letters supplied, then measure move-row coverage.")
    elif misses and any(row["absent_planted_rows"] for row in misses):
        next_task = ("Port the M43 menu rule to 83 cards and measure planted-row coverage "
                     "on fresh opened 840-letter plants.")
    elif misses:
        next_task = ("Test the frozen v6 row ordering on fresh opened 83-card plants with "
                     "840 letters supplied and measure the number that read.")
    elif stage1["status"] != "PASS":
        next_task = ("Freeze v4 in explicit iteration and row-sweep counts so matched plants "
                     "and shuffles can share identical prefix work under one verified schedule.")
    else:
        next_task = "Run and grade the sealed 83-card 840-letter panel under its published budget."
    return opening, next_task


def table_row(tag, row):
    accuracy = f'{row["correct"]:,}/1,027' if row["correct"] is not None else "No certified count"
    count = row["pre_read"]["hidden_positions"]
    mark = "plant-like" if row["pre_read"]["plant_like"] else "below cutoff"
    replay = f'{row["replay"]["messages"]}/9' if row["replay"] else "No key"
    return (f'| {tag} | {row["selected_start"]} | {row["supplied_replay"]}/840 | {accuracy} | '
            f'{replay} | {count}/187 ({mark}) | {row["proposal_cpu_seconds"]:,.2f} | '
            f'{row["cpu_seconds"]:,.2f} |')


def miss_details(tag, row):
    audit = row["oracle"]
    names, moves = audit["wrong_reset_names"], audit["wrong_used_rows"]
    absent = audit["absent_planted_rows"]
    if audit["rows"]:
        ranks = ", ".join(
            f'{chr(cell["letter"] + 97) if cell["letter"] < 26 else "space"} '
            f'{cell["v4_rank"]:,} ({"in" if cell["in_menu"] else "out"})'
            for cell in audit["rows"])
        rank_note = f" Native ranks of the planted replacements, with stored menu membership, were {ranks}."
    else:
        rank_note = ""
    variants = audit["supplied_replays"]
    partial = row["partial_accuracy"]
    return (f'- {tag} had {names} wrong reset names and {moves} wrong used rows. '
            f'The menu omitted {absent} of those planted rows.{rank_note} '
            f'Fixing only names gave {variants["names_fixed"]}/840 supplied matches, and fixing only '
            f'rows gave {variants["rows_fixed"]}/840. Its pre-read guessed '
            f'{partial["correct_hidden_letters"]} of {partial["decoded_hidden_letters"]} reached '
            f'hidden letters correctly, with a longest correct run of '
            f'{partial["longest_consecutive_correct_hidden"]}.')


def retain(stage1, stage2):
    # The reciprocal experiment was slower than the retained exact NEON division.
    (WORK / "kernels-recip.dylib").unlink(missing_ok=True)
    if read(OUT / "REPRODUCTION.json"):
        (WORK / "kernels.tmp.dylib").unlink(missing_ok=True)
        regenerated = WORK / "regenerated"
        if regenerated.exists():
            shutil.rmtree(regenerated)
    temp = WORK / "tmp"
    if temp.exists():
        shutil.rmtree(temp)
    temp.mkdir()
    selected = {}
    for tag, spec in stage2["cases"].items():
        result = read(checked(spec))
        selected[tag] = {k: result[k] for k in ("selected_proposal", "selected_soft", "witness")}
        for asset in selected[tag].values():
            if asset:
                checked(asset)
    files = [path for path in WORK.rglob("*") if path.is_file()]
    bulk_size = sum(path.stat().st_size for path in files)
    if bulk_size >= 1 << 30:
        # Keep proposals, weight banks, traces, case inputs and all certified witnesses.
        # Scratch logs for individual reader phases can be regenerated from their receipt.
        phase_logs = WORK / "opened" / "workers"
        for phase in ("repair", "v2", "repair_v2", "engine"):
            for log in phase_logs.glob(f"*.{phase}.*.log"):
                log.unlink()
        bulk_size = sum(path.stat().st_size for path in files if path.exists())
    checkpoint("RETENTION", status="RECORDED", fast_library=stage1["library"], retained_bytes=bulk_size,
               selected=selected, generated_directory=str(WORK.relative_to(ROOT)),
               compile="mkdir -p generated/fastprop83_1737/tmp && "
                       "TMPDIR=generated/fastprop83_1737/tmp "
                       "CLANG_MODULE_CACHE_PATH=generated/fastprop83_1737/tmp "
                       "clang++ -std=c++20 -O3 -ffp-contract=off -Wall -Wextra -Werror -dynamiclib "
                       "scripts/fp1737_kernels.cpp scripts/fp1737_rank.cpp -framework Accelerate "
                       "-o generated/fastprop83_1737/kernels.tmp.dylib && "
                       "mv generated/fastprop83_1737/kernels.tmp.dylib generated/fastprop83_1737/kernels.dylib",
               archived_benchmark="python -B scripts/fp1737_propose.py profile benchmark fast",
               opened_input_regeneration="python -B scripts/fp1737_opened.py regenerate",
               requirements="macOS arm64, clang++, Apple Accelerate, loop Python 3.12 venv, "
                            "v4 pins, archived synthetic packet and root files",
               archival_changes="None. Historic EN0 proposals and witnesses are preserved.")


def render(stage1, stage2, stage3, reads, headline, next_task):
    factor = stage1["speedup"]
    profile = ("Profiling English 900 at starts 13 and 18 showed that the stock proposal spends most "
               "of its time projecting card probabilities, traversing the supplied prefix tree, and "
               "ranking moves. The native code reuses the forward probability tape, uses the same "
               "Accelerate matrix products and reduction order, and preserves the row enumeration and "
               "tie order. It also writes byte-identical checkpoint formatting. The identity and speed "
               "comparisons used unprofiled runs.")
    reason = ("The speed target was 2×. The five checked starts completed their normal work, but two "
              "full archived schedules stopped their final start on the shared CPU cap. The native "
              "version remained out of the 840-letter trial." if stage1["status"] != "PASS" else
              "The native implementation met its identity and speed criteria and was used for the "
              "840-letter trial.")
    rows = ["# 83-card proposal speed at 840 supplied letters · Step 1737", "", f"**{headline}**",
            "", f'On five archived starts, the native proposer ran **{factor:.2f}× faster** '
            f'({stage1["stock_cpu_seconds"]:.2f} to {stage1["optimized_cpu_seconds"]:.2f} CPU seconds). '
            "The reset names, ordered menus, move rows, weight bank bytes, scores and progress matched "
            "exactly after excluding elapsed-time fields. Substituting the rerun starts in their "
            "archived pools kept start 18 first in all three cases.", "", profile + " " + reason,
            "", "The known key and archived witness each replayed all nine messages. The pre-exec "
            "footprint test accepted the 5 GiB limit and its smaller over-limit control was killed. "
            f"[Prechecks]({STAGE}STAGE0.json) · [Archived comparison]({STAGE}STAGE1.json)", "",
            "The opened cases used local passages from *Pride and Prejudice* and *Kevät ja takatalvi*, "
            "held out from step 1728. The English control shuffled only eligible hidden cells. "
            "The published cutoff of 30 counts hidden letters the proposal can reach before the first "
            "impossible glyph in each message. It had no effect on selection or the reading allowance. "
            "The English plant and shuffle had identical supplied glyphs, proposal masks and selected "
            f"proposals, so their pre-read difference came from the hidden glyph order. "
            f"[Matched inputs]({STAGE}MATCHED_INPUTS.json)",
            "", "| Case | Start | Supplied replay | Correct | Re-encryption | Pre-read | Proposal CPU s | Read CPU s |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
            *(table_row(tag, reads[tag]) for tag in ("en840", "fi840", "en840-shuffle") if tag in reads),
            "", f"[Frozen cutoff]({STAGE}PREREAD_CUTOFF.json) · [Opened inputs]({STAGE}STAGE2_INPUTS.json) · "
            f"[Opened decisions]({STAGE}STAGE2.json) · [Byte-identical rebuild]({STAGE}REPRODUCTION.json)"]
    if any("oracle" in row for row in reads.values()):
        rows.extend(["", *(miss_details(tag, row) for tag, row in reads.items() if "oracle" in row)])
    if stage3["status"] == "PUSHED":
        rows.extend(["", f'[Sealed 840 commitments]({STAGE}SEALED_840.json) were pushed without a solver run.'])
    else:
        rows.extend(["", "No sealed 840 commitments were pushed."])
    rows.extend(["", f"Native code, archived benchmark files, the opened proposals and any certified witnesses "
                 f"are retained in the repository or in lane-local generated storage. Early clang "
                 f"builds used the macOS temporary directory for object files. The retained build "
                 f"recipe directs these files to repository scratch. [Retained artifacts]({STAGE}RETENTION.json)",
                 "", f"NEXT: {next_task}", ""])
    REPORT.write_text("\n".join(rows))


def ledger(stage1, reads):
    text = LEDGER.read_text()
    pending = sorted((LEDGER.parent / "pending").glob("*_IDEAS_ROWS.md"))
    blocks = []
    for path in pending:
        spec = pin(path)
        marker = f"<!-- FOLDED1737 {spec['path']} {spec['sha256']} -->"
        if marker not in text:
            blocks.append(marker + "\n" + path.read_text().strip().replace("](../", "]("))
        path.unlink()
    if text.startswith("## Daily summary — November 24, 2026 UTC, step 1737"):
        if blocks:
            LEDGER.write_text(text.rstrip() + "\n\n" + "\n\n".join(blocks) + "\n")
        return pending

    qualified = sum(row.get("qualifies", False) for row in reads.values())
    null = reads.get("en840-shuffle")
    null_sentence = ("The shuffled copy yielded no key in the allotted search." if null and null["keyless"]
                     else "The shuffled copy yielded a key." if null else
                     "The shuffled copy remained pending at the end of the session.")
    daily = ["We tested a faster way to propose keys for the eighty-three-card practice puzzle.",
             "It matched all five saved trials and ran about "
             f"{stage1['speedup']:.2f} times as fast.",
             "We then tried two fresh book passages with 840 of their letters supplied.",
             ("Both practice puzzles met the reading target." if qualified == 2 else
              f"{qualified} of the two practice puzzles met the reading target."),
             null_sentence]
    audit = " ".join(
        f"{tag} had {row['oracle']['wrong_reset_names']} wrong names, "
        f"{row['oracle']['wrong_used_rows']} wrong used rows and "
        f"{row['oracle']['absent_planted_rows']} planted rows outside its stored menus."
        for tag, row in reads.items() if "oracle" in row
    ) or ("Both opened plants met the reading target." if qualified == 2 else
          "The completed plants and any pending cases are recorded in the report.")
    outcome = " ".join(
        f'{tag} reached {row["pre_read"]["hidden_positions"]} hidden letters'
        + (f' and read {row["correct"]:,}/1,027.' if row["correct"] is not None else
           f' and finished with {row["status"].lower().replace("_", " ")}.')
        for tag, row in reads.items()
    )
    own = [
        "## Daily summary — November 24, 2026 UTC, step 1737", "", *daily, "",
        "## Step 1737 · 83-card proposer and opened 840-letter practice", "",
        "| Tier 1 ID | Hypothesis and test | Verdict | Result |",
        "| --- | --- | --- | --- |",
        f"| 1737-FASTPROP83 | Compare the native proposer with archived v4. | UNCLEAR | "
        f"5/5 exact proposal payloads with matching scores and selected starts. "
        f"{stage1['speedup']:.2f}×. Speed and full-budget criteria {stage1['status'].lower().replace('_', ' ')}. |",
        f"| 1737-OPEN83-840 | Read fresh opened plants and a matched shuffle with a report-only pre-read. "
        f"| UNCLEAR | {outcome} |",
        f"| 1737-OPEN83-SPLIT | Compare the selected proposal with the known synthetic reset names and move rows. "
        f"| UNCLEAR | {audit} |",
        "", "[Report](FASTPROP83_20261124.md)", "",
    ]
    LEDGER.write_text("\n".join(own) + "\n" + "\n\n".join([*blocks, text.rstrip()]) + "\n")
    return pending


def close():
    assert awake() < deadline()
    git("pull", "--rebase", "origin", "main")
    stage1, stage2, stage3 = (read(OUT / f"STAGE{i}.json") for i in (1, 2, 3))
    reads = {tag: read(checked(spec)) for tag, spec in stage2["cases"].items()}
    headline, next_task = verdict(reads, stage1, stage2)
    retain(stage1, stage2)
    render(stage1, stage2, stage3, reads, headline, next_task)
    deleted = ledger(stage1, reads)
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], cwd=ROOT, check=True)
    subprocess.run(["node", "tests/test_research_map.cjs"], cwd=ROOT, check=True)
    workers = [trial["timing"] for row in reads.values() for trial in row["trials"].values()]
    workers += [start["timing"] for tag in reads
                for start in read(OUT / f"PROPOSALS_{tag}.json")["starts"]]
    assert all(worker["reaped"] for worker in workers)
    checkpoint("CLOSEOUT", status="COMPLETE", stage1=stage1["status"], stage2=stage2["status"],
               stage3=stage3["status"], folded=[str(p.relative_to(ROOT)) for p in deleted],
               reaped_workers=len(workers), report=pin(REPORT), next=next_task)
    if deleted:
        git("add", "--", *deleted)
    paths = [REPORT, LEDGER, Path(__file__).resolve(),
             *(path for path in OUT.glob("*.json") if git("ls-files", "--", path).stdout == b"")]
    map_path = ROOT / "data/research-map.json"
    if git("diff", "--name-only", "--", map_path).stdout:
        paths.append(map_path)
    print(publish("Report the 83-card proposal speed and opened 840-letter reads", paths))
    if deleted:
        assert not git("ls-tree", "-r", "--name-only", "origin/main", "--", *deleted).stdout


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
