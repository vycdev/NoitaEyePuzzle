"""Write compact ladder evidence and the pending Tier 1 rows."""
from pathlib import Path
import sys

from sc1409_replay_io import pin, read
from w4l1473_run import CAP, LIMIT, commit_paths
from w4l1473_watch import GIB, OUT, WORK, checkpoint, remaining, setup

REPORT = Path("notes/W4LADDER_20261119.md")
PENDING = Path("notes/pending/step1473_IDEAS_ROWS.md")
LAWS = {
    "A": "L1249",
    "B": "L1249 plus single swaps",
    "C": "W4, adding 4-cycles",
}


def cells(case):
    timing = case["timing"]
    best = case["best_correct"]
    c1 = case["C1"]
    first = case["first_certificate_from_launch_seconds"]
    return " | ".join([
        str(case["certificates"]), "—" if first is None else f"{first:.1f}",
        "—" if best is None else str(best), "abstain" if c1 is None else str(c1["correct"]) if c1["correct"] is not None else "return",
        str(case["distinct_legal_keys"]), f'{case["conflicts"]:,}' if case["conflicts"] is not None else "—",
        f'{timing["peak_rss_bytes"] / GIB:.3f}', case["miss"] or case["status"],
    ])


def table(rows):
    lines = [
        "| Case | Certs | First s | Best | C1 | Keys | Conflicts | Peak GiB | Outcome |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for label, case in rows.items():
        lines.append(f"| {label} | {cells(case)} |")
    return "\n".join(lines)


def manifest():
    paths = []
    for folder in ("outputs", "inputs", "answers", "sources", "evaluator"):
        relative = WORK / folder
        if relative.is_dir():
            paths.extend(p for p in relative.iterdir() if p.is_file())
    paths.extend(p for p in WORK.iterdir() if p.is_file() and p.name != ".gitignore")
    records = []
    seen = {}
    for file in ("DEV_INPUTS", "PANEL_INPUT_SEAL"):
        path = OUT / f"{file}.json"
        if path.exists():
            for row in read(path)["cases"].values():
                if "answer" in row:
                    seen[row["answer"]["path"]] = row["answer"]
    for path in sorted(paths):
        if str(path) in seen and path.stat().st_mode & 0o777 == 0:
            records.append(seen[str(path)])
        else:
            records.append(pin(path))
    checkpoint("BULK_MANIFEST", regeneration="REPRODUCE.md", files=records)


def write_reports():
    pins = read(OUT / "STAGE0.json")
    stage1 = read(OUT / "STAGE1.json")
    dev = read(OUT / "STAGE2.json")
    panel_path = OUT / "STAGE3.json"
    panel = read(panel_path) if panel_path.is_file() else None
    rungs = stage1["tests"]
    tally = dev["passes"]
    bp = dev["breakpoint"]
    if bp == "A":
        finding = "The channelled ladder first missed at rung A, before single swaps or 4-cycles were added."
    elif bp is None:
        finding = "All three channelled rungs met the development threshold."
    else:
        addition = "single swaps" if bp == "B" else "4-cycles"
        finding = f"The channelled ladder first missed at rung {bp}, which adds {addition}."
    new, old = dev["channelled_C_passes"], dev["legacy_C_passes"]
    comparison = f"On the paired full-W4 plants, the channelled engine passed {new}/2 and the frozen 1471 engine passed {old}/2."
    extra = ""
    if panel:
        null = panel["cases"].get("panel_null")
        description = "absent" if null is None else f'{null["certificates"]} certificates'
        extra = (f'\n## Fresh rung {panel["rung"]} panel\n\n'
                 f'{panel["passes"]}/4 qualifying C1 returns. Null {description}. '
                 f'{panel["status"]}. [Panel](../results/w4ladder_1473_20261119/STAGE3.json)\n\n'
                 + table(panel["cases"]) + "\n")
        if panel["status"] == "PASS":
            extra += ("\nA later sealed W4 recovery gate can use the pinned driver and fresh source reservation "
                      "procedure with independently chosen panel cases. This panel was conditional on development.\n")
    else:
        extra = "\nThe conditional fresh panel and its null were skipped because neither B nor C passed 2/2.\n"

    if panel and panel["status"] == "PASS":
        next_task = f"Freeze a separate fresh recovery gate for rung {panel['rung']} using the validated channelled solver."
    elif bp == "A":
        next_task = "Find which supplied information makes the frozen rung A solver recover the floor-reader plants it missed."
    elif bp == "B":
        next_task = "Test a matched A/B search that keeps the L1249 transport unchanged and adds only the single-swap branch."
    else:
        next_task = "Test 4-cycles on fresh W4 plants with the move types supplied and card names unknown."

    start = read(OUT / "START.json")["initial"]
    counts = pins["catalogue"]["rungs"]
    tiny = rungs["catalogue7"]["rungs"]
    toys = rungs["toys"]
    phase_rows = []
    for rung in "ABC":
        profile = rungs[rung]["profile"]
        phase_rows.append(
            f'| {rung} | {counts[rung]:,} | {tiny[rung]["rows"]} | {profile["counts"]["clauses"]:,} | '
            f'{profile["counts"]["variables"]:,} | {profile["rss_bytes"] / GIB:.3f} |'
        )
    source = read(OUT / "DEV_INPUTS.json")
    b_swaps = [source["cases"][f"B_{lang}"]["types"].get("swap", 0) for lang in ("en", "fi")]
    c_cycles = [source["cases"][f"C_{lang}"]["types"].get("4-cycle", 0) for lang in ("en", "fi")]
    links = "../results/w4ladder_1473_20261119"
    validation = (
        "The 1471 rebuild recovered 1,027/1,027 with the true move rows and proved the wrong legal row UNSAT. "
        "Its L1249 replay and channelled A each reproduced 400 ordered texts and the exact C1 return, "
        "with 3,600 message replays apiece. Native L1249 equals the even W4 set by count and membership. "
        f'At seven cards, all rung sets matched the catalogue. Across {toys["toys"]} toys, C, 1471 and brute force '
        f'agreed on {toys["keys"]} legal keys and {toys["texts"]} case-level distinct texts. '
        "Supplied rows recovered 1,027/1,027 on one plant per rung. "
        f"[Pins]({links}/STAGE0.json) · [Validation and load]({links}/STAGE1.json)"
    )
    REPORT.write_text(f"""# W4LADDER · step 1473

**{finding}** {comparison}

## Controls

{validation}

| Rung | 29-card moves | 7-card moves | Clauses at 449 known | Variables | Load GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(phase_rows)}

The move-only arcs reuse the exact push literals in the transport. A exposes the pinned narrow one-hot selectors and two-swap transport. B allows one active swap and uses up to two ordered factors. C uses up to three. Each native root uses the corresponding move bank. The channels tie the type to swap activity and pair each off-diagonal arc with the required presence or absence of its reverse.

## Opened development ladder

All six plants use 29 cards, floor readers, unknown names and 449/1,027 known characters. English and Finnish each share their text draw and starting key RNG seed across rungs. The B keys have {b_swaps[0]}/{b_swaps[1]} single swaps and the C keys have {c_cycles[0]}/{c_cycles[1]} 4-cycles, in English/Finnish order. Every certificate was checked against all nine messages. Each search had {CAP:,} awake seconds and a {LIMIT}-text cap. C1 needed 1,007/1,027. [Inputs]({links}/DEV_INPUTS.json) · [Grades]({links}/STAGE2.json)

{table({tag: dev["cases"][tag] for tag in ("A_en", "A_fi", "B_en", "B_fi", "C_en", "C_fi", "C_en_1471", "C_fi_1471")})}

C1 passed {tally["A"]}/2, {tally["B"]}/2 and {tally["C"]}/2 on A, B and C. The legacy comparison measures full W4 on the same two plants. The ladder measures bounded recovery under these source draws, rules and caps.
{extra}
The clock began at {start["utc"]} with {start["free_kib"] / (1 << 20):.3f} GiB free. Every solver child was timed and reaped under a 4 GiB watchdog and a 6 GiB launch disk floor. Only synthetic messages entered the solvers. [Bulk hashes and regeneration]({links}/BULK_MANIFEST.json)

NEXT: {next_task}
""")

    PENDING.parent.mkdir(exist_ok=True)
    PENDING.write_text(f"""# Step 1473 pending Tier 1 rows

{finding} {comparison}

| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |
| --- | ---: | ---: | --- | --- | --- | --- |
""" + "".join(
        f'| 2026-11-19 | 1473 | 1 | {law}, 29 cards, names unknown, floor readers supplied, 7/16 known. '
        f'Channelled clause search with frozen C1. | {tally[rung]}/2 at or above 1,007/1,027. '
        f'{sum(dev["cases"][f"{rung}_{lang}"]["certificates"] for lang in ("en", "fi"))} certificates. '
        f'| 1,200 s and 400 texts per case, 4 GiB watchdog. | [W4LADDER](../W4LADDER_20261119.md) |\n'
        for rung, law in LAWS.items()
    ))
    return next_task


if __name__ == "__main__":
    setup()
    assert remaining() > 60
    manifest()
    next_task = write_reports()
    checkpoint("CLOSEOUT", status="REPORT_READY", report=pin(REPORT), pending=pin(PENDING),
               next_task=next_task)
    if "--commit" in sys.argv:
        paths = [REPORT, PENDING, OUT]
        revision = commit_paths("Report synthetic W4 move-type recovery ladder", paths)
        print(revision, flush=True)
