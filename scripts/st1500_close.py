"""Write and publish the seed pilot report and side-lane ledger rows."""
from pathlib import Path
import subprocess

from st1500_common import LABELS, OUT, WORK, checkpoint, pin, publish, read, setup, verify
from st1500_run import records

NOTE = Path("notes/SEEDTAIL_20261120.md")
PENDING = Path("notes/pending/step1500_IDEAS_ROWS.md")
REPRODUCE = OUT / "REPRODUCE.md"


def cell(row):
    if row is None:
        return "—"
    first = row["first_model_seconds"]
    mark = f"{first:.1f}" if first is not None else (
        "cap" if row["status"] in {"CAPPED", "time"} else row["status"])
    score = row["best_correct"]
    return f"{mark} / {row['certificates']} / {score if score is not None else '—'} / {'yes' if row['found_98'] else 'no'}"


def exact_hidden_suffixes(stage1):
    """Count complete public-prose suffixes independently of the language selector."""
    intake = read(OUT / "INPUTS.json")["cases"]
    result = {}
    for label, entry in intake.items():
        truth = read(verify(entry["answer"]))["plaintext"]
        prefixes = [line.index(None) for line in read(verify(entry["clause"]))["crib"]]
        values = []
        for seed in stage1["results"].get(label, {}):
            artifact = stage1["artifacts"][f"pilot_{label}_s{seed}"]
            for row in records(artifact):
                text = row["witness"]["plaintext"]
                values.append(sum(a[k:] == b[k:] for a, b, k in zip(text, truth, prefixes, strict=True)))
        result[label] = max(values, default=0)
    return result


def main():
    setup()
    start, stage0, stage1 = [read(OUT / f"{part}.json") for part in ("START", "STAGE0", "STAGE1")]
    stage2_file = OUT / "STAGE2.json"
    stage2 = read(stage2_file) if stage2_file.exists() else None
    next_task = "Trace the first wrong hidden letter in certified M2 and M3 texts with the true layouts supplied."
    if stage2 and stage2["status"] == "HANDOFF":
        next_task = "Run the sealed four-plant restart portfolio and suffix shuffle with frozen C1."
    elif stage2 and stage2["status"] == "PASS":
        next_task = "Qualify the frozen restart portfolio on four fresh 31-card synthetic plants."
    elif stage2 and stage2["status"] == "FAIL":
        next_task = "Locate the first hidden-letter divergences in the fresh portfolio's missed plants."
    toys = stage0["checks"]["toys"]["result"]
    checks = [run["timing"] for run in stage0["checks"].values()]
    attempts = stage0["preliminary_loader_timeouts"]
    checks.extend(read(row["path"]) for row in attempts)
    checks.extend(run["timing"] for run in stage1["artifacts"].values())
    if (OUT / "STAGE2_INPUT_SEAL.json").exists():
        checks.extend(read(OUT / "STAGE2_INPUT_SEAL.json")["root_timing"].values())
    if (OUT / "STAGE2_C1_SEAL.json").exists():
        checks.extend(run["timing"] for row in read(OUT / "STAGE2_C1_SEAL.json")["outputs"].values()
                      for run in row["runs"])
    assert all(run["reaped"] for run in checks)
    peak = max(run["peak_rss_bytes"] for run in checks)
    minimum_disk = min(run["free_bytes_before"] for run in checks)
    passed = sum(stage1["misses"].values())
    contrasts = sum(stage1["contrasts"].values())
    suffixes = exact_hidden_suffixes(stage1)
    readable = [label for label in LABELS if suffixes[label] or any(run["readable"] or run["found_98"]
                    for run in stage1["results"].get(label, {}).values())]
    verdict = stage1["verdict"]
    freeze = read(WORK / "published_freeze.json")["revision"]
    lead = f"**{verdict}.** The frozen rule counted {passed}/4 misses and {contrasts}/2 contrasts."
    prose = ("Readable synthetic text appeared in " + ", ".join(readable) + "."
             if readable else "The frozen reading diagnostics flagged no synthetic return.")
    matrix = [
        "| Case | Archived unseeded first 300 s | Seed 1 | Seed 2 | Seed 3 | Seed 4 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for label in LABELS:
        rows = stage1["results"].get(label, {})
        base = stage0["original_300"][label]
        values = [cell(base)] + [cell(rows.get(str(seed))) for seed in range(1, 5)]
        matrix.append(f"| {label} | " + " | ".join(values) + " |")
    body = [
        "# SEEDTAIL · November 20, 2026",
        f"{lead} {prose}",
        "The six archived cases used supplied floor-family readers, 449 known characters and L1249. "
        "M1 is 1495 Finnish 30-card fi0, M2 and M3 are 1496 en1 and fi0, M4 is the archived 1495 Finnish "
        "31-card fi0, and C1 and C2 are 1487 en1 and sealed fi1.",
        "## Formula and replay checks",
        f"All six rebuilt streams were byte-identical to streams re-emitted by their pinned archive implementations. "
        "Clause counts, family counts and fixed topology matched the recorded runs. The original full clause streams "
        "were never saved. All six mapped planted assignments replayed nine messages exactly and all six legal "
        "wrong rows preserved 449 opening reads and were proved UNSAT in the full formula. "
        f"Each of four transforms preserved all {toys['keys']} legal key and text pairs on {len(toys['cases'])} "
        f"seven-card toys ({toys['texts']} distinct texts counted across toys).",
        "Two preliminary M1 probes with a Python clause shuffle capped at 220 seconds. The frozen native shuffle "
        "passed qualification. The correctness child proved the wrong row before adding the mapped planted units."
        if attempts else "",
        "## Frozen 300-second pilot",
        "Cells give first-model seconds, distinct nine-message certificates, best character score out of 1,027, "
        "and whether a certified candidate reached 1,007. The cap includes startup, formula building and the shuffle. "
        "The baseline slices the archived runs at 300 seconds using their recorded model timestamps.",
        "\n".join(matrix),
        "The archived English contrast also capped in its first 300 seconds. The step 1495 diagnostic "
        "found its first E+P model at 482.7 seconds.",
        "M1/M4 qualify with any physical model. M2/M3 require 1,007 matching characters and exact legal re-encryption. "
        "The result covers these seed transforms and this time cap.",
    ]
    if stage1["omissions"]:
        body.append("Awake or disk constraints omitted these scheduled runs: " + ", ".join(
            f"{row['case']} seed {row['seed']} ({row['reason']})" for row in stage1["omissions"]) + ".")
    if stage2 is None:
        body.append("The fresh stage stayed closed." if stage1["status"] == "STOP" else
                    "The fresh stage is pending.")
    elif stage2["status"] == "HANDOFF":
        body.append("Fewer than 100 minutes remained at fresh-stage entry. The four new plants and suffix shuffle "
                    "were sealed before search with four consecutive 300-second E+P seeds per case and frozen C1. "
                    "The seal is ready for the next executor.")
    else:
        body.append(f"Fresh portfolio result: {stage2['status']}.")
        if "cases" in stage2:
            for label, row in stage2["cases"].items():
                if label == "shuffle":
                    body.append(f"The shuffle was {'silent' if row['silent'] else 'not silent'} under frozen C1.")
                else:
                    picked = row["selected_correct"]
                    body.append(f"C1 {'abstained' if picked is None else f'selected {picked}/1,027'} for {label}. "
                                f"The best certified score was {row['best_correct']}.")
    builds = [run["build_seconds"] for rows in stage1["results"].values() for run in rows.values()
              if run["build_seconds"] is not None]
    if builds:
        body.append(f"Seeded formula construction and loading took {min(builds):.1f}–{max(builds):.1f} awake seconds. "
                    "The run receipts record child CPU time separately from awake time.")
    if any(suffixes.values()):
        body.append("Most exact hidden suffixes in one certificate by case: " + ", ".join(
            f"{label} {n}/9" for label, n in suffixes.items() if n) + ".")
    body += [
        f"The run began at {start['utc']}, with {start['free_bytes_at_start'] / 2**30:.2f} GiB free. "
        f"The lowest free space at child launch was {minimum_disk / 2**30:.2f} GiB and peak child RSS was "
        f"{peak / 2**30:.2f} GiB. The {len(checks)} timed children in the receipts were reaped. "
        f"The pilot freeze was published as `{freeze[:10]}`. All inputs were synthetic.",
        "[Qualification](../results/seedtail_1500_20261120/STAGE0.json) · "
        "[Freeze](../results/seedtail_1500_20261120/FREEZE.json) · "
        "[Pilot and run receipts](../results/seedtail_1500_20261120/STAGE1.json)",
        "NEXT: " + next_task,
    ]
    NOTE.write_text("\n\n".join(filter(None, body)) + "\n")
    second = ("The continue rule opened a sealed fresh portfolio." if stage1["status"] == "CONTINUE" else
              "The fresh portfolio stayed closed.")
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text(
        "# Step 1500 · SEEDTAIL\n\n"
        f"The seed pilot qualified {passed} of four archived misses and {contrasts} of two contrasts. {second}\n\n"
        "| Step / tier | Hypothesis and expected observation | Test | Result |\n"
        "| --- | --- | --- | --- |\n"
        f"| 1500-SEED-CHECK / Tier 1 | Changing solver seed and formula order changes search while preserving the legal puzzle solutions. | Exhaustive seven-card keys plus six full formulas and wrong-row controls. | PASS. {toys['keys']} keys per seed, 6 SAT planted keys, 6 UNSAT wrong rows. |\n"
        f"| 1500-SEED-PILOT / Tier 1 | A frozen seed menu repairs at least two misses while both contrasts still solve. | Supplied floor-family readers, 300 seconds each, {len(stage1['artifacts'])} runs. | {verdict}. {passed}/4 misses, {contrasts}/2 contrasts. |\n\n"
        "[Report](../SEEDTAIL_20261120.md) · [Receipts](../../results/seedtail_1500_20261120/)\n"
    )
    REPRODUCE.write_text(
        "# SEEDTAIL reproduction\n\n"
        "Use macOS and the pinned Python environment. Allocate one worker. Add the clone-local ignore "
        "entry `/generated/st1500/` and initialize a new START receipt with a UTC timestamp, "
        "`time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `awake_start_seconds`, a 10,800-second cap "
        "and the free bytes. The existing receipt is tied to its recorded host clock. "
        "Restore the exact allowlisted files in INPUTS.json. The two 1496 truth files are regenerated "
        "from the released development seeds and checked against the published answer hashes. The formula "
        "builder re-emits archive streams because raw CNFs were not kept.\n\n"
        "```sh\n"
        "~/eyeloop/venv/bin/python -B scripts/st1500_run.py stage0\n"
        "~/eyeloop/venv/bin/python -B scripts/st1500_run.py stage1\n"
        "```\n\n"
        "Stage 0 publishes the freeze before search. Stage 1 uses the exact listed order and records "
        "the SHA-256 and size of each child snapshot, certificate journal and log. Each child takes its "
        "own invocation time and one 300-second awake cap. The replay and correctness qualification "
        "also run under the one-child watchdog. Archive runtimes depend on lane contention. "
        "Bulk artifacts stay under `generated/st1500/`.\n"
    )
    closure = checkpoint("CLOSEOUT", status=stage1["status"], start=pin(OUT / "START.json"),
                         qualification=pin(OUT / "STAGE0.json"), pilot=pin(OUT / "STAGE1.json"),
                         fresh=pin(stage2_file) if stage2 else None, frozen_commit=freeze,
                         peak_rss_bytes=peak, min_launch_free_bytes=minimum_disk,
                         all_children_reaped=True, timed_children=len(checks),
                         preliminary_loader_timeouts=attempts,
                         readable_synthetic_cases=readable, max_exact_hidden_suffixes=suffixes,
                         report=pin(NOTE), pending_rows=pin(PENDING))
    script = Path(__file__).resolve().relative_to(Path.cwd())
    paths = [script, NOTE, PENDING, REPRODUCE, OUT / "CLOSEOUT.json", OUT / "STAGE1_START.json",
             OUT / "STAGE1.json"]
    if stage2:
        paths.append(stage2_file)
    # Stage 1 is already committed when a fresh freeze was published.
    unstaged = set(subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard", "--", *map(str, paths)], text=True).splitlines())
    revision = publish("Report the Noita seed restart pilot", [path for path in paths if str(path) in unstaged])
    print(f"Published {revision}, peak {closure['peak_rss_bytes'] / 2**30:.2f} GiB", flush=True)


if __name__ == "__main__":
    main()
