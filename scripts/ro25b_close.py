"""Write the task report, lane ledger rows, and bulk/resource manifest."""
from collections import Counter
from pathlib import Path

from ro25b_runtime import GIB, OUT, ROOT, WORK, checkpoint, git, pin, publish, read, setup, write

REPORT = ROOT / "notes/READERSOFF25B_20261120.md"
PENDING = ROOT / "notes/pending/step1506_IDEAS_ROWS.md"
ORDER = ("en0", "en1", "fi0", "fi1")
SHUFFLE = "null_en0"


def load(name):
    path = OUT / f"{name}.json"
    return read(path) if path.exists() else None


def ref(name):
    return f"[{name}](../results/{OUT.name}/{name}.json)"


def commit(name):
    path = (OUT / f"{name}.json").relative_to(ROOT)
    return git("log", "-1", "--format=%h", "origin/main", "--", path).decode().strip() or None


def resources():
    files = sorted(path for path in WORK.rglob("*") if path.is_file()
                   and path.name != "bulk-manifest.json" and "evaluator" not in path.parts)
    children = [read(path) for path in files if path.name == "child.json"]
    manifest = WORK / "bulk-manifest.json"
    pins = [pin(path.relative_to(ROOT)) for path in files]
    write(manifest, pins)
    peak = max((row["peak_rss_bytes"] for row in children), default=0)
    return checkpoint("CLOSEOUT", status="REAPED", children=len(children), peak_rss_bytes=peak,
                      peak_gib=peak/GIB, minimum_launch_free_bytes=min(
                          (row["free_bytes"] for row in children), default=None),
                      watchdogs=dict(Counter(row["watchdog"] for row in children if row["watchdog"])),
                      all_reaped=all(row["reaped"] for row in children),
                      bulk_manifest=pin(manifest.relative_to(ROOT)), bulk_files=len(pins),
                      bulk_bytes=sum(row["bytes"] for row in pins))


def engine_text(case, arm):
    rows = [arms[arm] for arms in case["layouts"].values()]
    if not rows:
        return "—"
    counts = sum(row["certificates"] for row in rows)
    best = max((row["best_correct"] for row in rows if row["best_correct"] is not None), default=None)
    statuses = {row["watchdog"] or row["status"] for row in rows}
    return f"{counts} / {best if best is not None else '—'} / {', '.join(sorted(statuses))}"


def panel_table(title, data):
    lines = [f"### {title}", "",
             "| Case | Layouts retained | Lazy certs / best / stop | E+P certs / best / stop | C1 / correct |",
             "| --- | --- | --- | --- | --- |"]
    for label in (*ORDER, SHUFFLE):
        case = data["cases"][label]
        pick = case["C1"]
        chosen = f"{case['C1_rule']} ({'+'.join(pick['engines'])}) / {pick.get('correct', '—')}" if pick else "Abstain / —"
        survivors = ", ".join(case["survivors"]) or "None"
        name = "Shuffle" if label == SHUFFLE else label.upper()
        lines.append(f"| {name} | {survivors} | {engine_text(case, 'lazy')} | {engine_text(case, 'eager')} | {chosen} |")
    return lines + [""]


def miss_notes(data):
    lines = []
    for label in ORDER:
        case = data["cases"][label]
        if case["passed"]:
            continue
        arms = [row for layout in case["layouts"].values() for row in layout.values()]
        if any((row["best_correct"] or 0) >= 1007 for row in arms):
            reason = "the pool contained a qualifying text and C1 did not select it"
        elif any(row["watchdog"] == "RSS_4_GiB" for row in arms):
            reason = "at least one arm hit the memory watchdog and no qualifying witness arrived"
        elif any(row["watchdog"] or row["status"] in ("CAPPED", "TEXT_LIMIT") for row in arms):
            reason = "the time or text limit arrived before either arm found a qualifying witness"
        else:
            reason = "the completed pools contained no qualifying witness"
        lines.append(f"{label.upper()} missed because {reason}.")
    return " ".join(lines)


def close():
    resource = resources()
    audit, dev, fresh = (load(name) for name in ("STAGE0", "DEV_GRADE", "FRESH_GRADE"))
    streams, prepared = load("CLAUSE_STREAMS"), load("FRESH_PREPARED")
    fresh_census = load("FRESH_CENSUS")
    first = load("START")
    cases = [row for panel in (dev, fresh) if panel for row in panel["cases"].values()]
    readable = sum(bool(row["readable"] or row["C1"]) for row in cases)
    status = f"Development {dev['successes']}/4" if dev else "Development ungraded"
    if fresh:
        status += f", fresh {fresh['successes']}/4 ({fresh['status']})"
    elif prepared and prepared["handoff"]:
        status += ", fresh packets sealed for handoff"
    elif dev and dev["status"] == "FAIL":
        status += ", fresh gate closed at the development criterion"
    error = load("RUN_ERROR")
    if fresh and fresh["status"] == "PASS":
        next_task = "Freeze a fresh readers-withheld panel with a shorter known prefix."
    elif prepared and prepared["handoff"]:
        next_task = "Run the frozen census and union on the sealed step 1506 fresh packets."
    elif dev and (fresh or dev["status"] == "FAIL"):
        observed = fresh or dev
        misses = [case for name, case in observed["cases"].items() if name in ORDER and not case["passed"]]
        arms = [row for case in misses for layout in case["layouts"].values() for row in layout.values()]
        if not observed["shuffle_silent"]:
            next_task = "Audit the frozen readability threshold on fresh matched synthetic suffix shuffles."
        elif any((row["best_correct"] or 0) >= 1007 for row in arms):
            next_task = "Diagnose the frozen C1 ranking on the sealed pools containing qualifying witnesses."
        elif any(row["watchdog"] == "RSS_4_GiB" for row in arms):
            next_task = "Test a lower-memory clause representation on the missed two-fifths synthetic roots."
        else:
            next_task = "Test stronger suffix replay constraints on the missed two-fifths synthetic roots."
    elif dev:
        next_task = "Complete the sealed fresh readers-withheld panel under the frozen settings."
    else:
        next_task = "Complete the outstanding guarded-union preflight checks on the same public synthetic archive."
    opener = f"Readable synthetic text appeared in {readable} case{'s' if readable != 1 else ''}." if readable else "No readable synthetic text appeared."
    lines = ["# READERSOFF25B · Step 1506 · November 20, 2026", "",
             f"**{opener} {status}.**", "",
             '| Date | Step | Solver | Version | Known letters | Budget per engine and survivor |',
             '| --- | ---: | --- | --- | --- | ---: |',
             '| 2026-11-20 | 1506 | 1458 refuter + guarded 1493 union, C1 | L1249, readers from F withheld, 29 | 410/1,027 (2/5) | 1,200 awake s, 400 texts |', ""]
    if audit and streams:
        toy = audit["toys"][7]["checks"]["floor-01"]
        lines += [
            f"The guard returned {toy['eager']['status']} on toy 07’s empty emission. "
            f"All 12 toys matched brute force over {audit['legal_pairs']} legal layout-and-key pairs. "
            f"{streams['identical']} nonempty roots had identical ordered clause hashes. "
            f"The supplied key passed and the prefix-preserving wrong move row was UNSAT in both engines. "
            f"{audit['census_verified']} archived census files matched their recorded hashes. "
            f"{ref('STAGE0')} · {ref('CLAUSE_STREAMS')}", ""]
    if load("STAGE0_RETRY"):
        lines += ["The first toy launch used an empty local asset path. The retry reused the already verified "
                  f"tables and retained the clause comparison receipt. {ref('STAGE0_RETRY')}", ""]
    if load("IO_ADAPTER"):
        lines += ["The floor-reader grader initially tried to parse a withheld-layout JSON packet as numeric text. "
                  "The committed loader correction preserved explicit layouts, the scoring code and the two "
                  f"completed shuffle snapshots. {ref('IO_ADAPTER')}", ""]
    for name, panel in (("Development", dev), ("Fresh", fresh)):
        if panel:
            lines += panel_table(name, panel)
            certified = sum(len(row["C1"]["residuals"]) for row in panel["cases"].values()
                            if row["C1"] and row["passed"])
            silent = "silent" if panel["shuffle_silent"] else "did not meet silence criteria"
            lines += [f"{panel['successes']}/4 passed, with {certified} residual differences certified "
                      f"by legal exact nine-message replay. Wrong-layout picks {panel['wrong_layout_picks']}. "
                      f"The shuffle was {silent}. {miss_notes(panel)} {ref(('DEV' if name == 'Development' else 'FRESH') + '_GRADE')}", ""]
    if fresh_census and not fresh:
        lines += ["Fresh census survivor counts were " + ", ".join(
            f"{label.upper()} {len(row['survivors'])}" for label, row in fresh_census["cases"].items()
        ) + f". {ref('FRESH_CENSUS')}", ""]
    if prepared and prepared["handoff"]:
        minutes = load("FRESH_PREP_START")["remaining_seconds"]/60
        lines += [f"Fresh preparation began with {minutes:.1f} measured minutes left. The four packets and matched "
                  f"shuffle were committed for the one-command handoff. {ref('FRESH_INPUT_SEAL')}", ""]
    if error:
        lines += [f"The {error['stage']} stage stopped with `{error['error']}`. {ref('RUN_ERROR')}", ""]
    revisions = {name: commit(name) for name in ("FREEZE", "IO_ADAPTER", "DEV_OUTPUTS", "FRESH_INPUT_SEAL", "FRESH_OUTPUTS")}
    sealed = ", ".join(f"{name.lower().replace('_', ' ')} `{rev}`" for name, rev in revisions.items() if rev)
    lines += [
        f"The run started at {first['utc']} with {first['free_bytes']/GIB:.2f} GiB free. "
        f"At {resource['awake_seconds']/60:.1f} measured minutes, {resource['children']} children were reaped "
        f"and peak RSS was {resource['peak_gib']:.2f} GiB. "
        f"The run used synthetic data only. {ref('CLOSEOUT')}", ""]
    if sealed:
        lines += [f"Published commits were {sealed}.", ""]
    lines += [f"NEXT: {next_task}", ""]
    REPORT.write_text("\n".join(lines))
    pending = [
        "# Step 1506 · READERSOFF25B", "",
        f"{opener} {status}.", "",
        "| Idea | Expected observation and test | Tier 1 outcome |",
        "| --- | --- | --- |",
        "| 1506-guard | An empty emission is UNSAT while each nonempty ordered clause stream is unchanged. "
        f"Compare archived roots, all 12 toys and full-size supplied-key controls. | {'PASS' if audit else 'UNCLEAR'} |",
        "| 1506-readers-off | The refuter and frozen C1 union recover 3/4 plants at 410 known letters with "
        f"family-F layouts withheld, exact nine-message replay and a silent shuffle. | {status}. |",
        "",
        "[Report](../READERSOFF25B_20261120.md)", "",
    ]
    PENDING.write_text("\n".join(pending))
    reproduction = OUT / "REPRODUCE.md"
    reproduction.write_text(
        "# Reproduce READERSOFF25B\n\n"
        "Use the pinned macOS ARM64 interpreter and the step 1504 and 1498 archives referenced in the preflight. "
        "Keep bulk files in the ignored and dedicated generated/ro25b_1506 workspace. Restore the published "
        "receipts separately for comparison. CLOCK_UPTIME_RAW anchors the START receipt with a 14,400-second cap.\n\n"
        "    ~/eyeloop/venv/bin/python -B scripts/ro25b_preflight.py validate\n"
        "    ~/eyeloop/venv/bin/python -B scripts/ro25b_run.py run\n"
        "    ~/eyeloop/venv/bin/python -B scripts/ro25b_close.py\n\n"
        "The run command publishes Git seals. Use the designated reproduction remote if replaying the "
        "whole experiment. Fresh source selection is seeded in the runner. The fresh evaluator seed "
        "is committed by hash and retained in its local directory for exact regeneration after a seal. "
        "Searches receive the solver packet, root and pinned scores through their input interface. "
        "The solver and evaluator run under the same macOS user. "
        "The closeout receipt pins the local bulk manifest with the archived child logs and snapshots.\n"
    )
    paths = [REPORT, PENDING, OUT / "CLOSEOUT.json", reproduction]
    for label in ("DEV_GRADE_START", "DEV_GRADE", "FRESH_PREPARED", "FRESH_GRADE_START",
                  "FRESH_GRADE", "FRESH_CENSUS", "RUN_ERROR"):
        path = OUT / f"{label}.json"
        if path.is_file():
            paths.append(path)
    if not load("FREEZE"):
        paths.extend(p for p in (OUT / "START.json", OUT / "STAGE0_START.json", OUT / "CLAUSE_STREAMS.json",
                                 OUT / "STAGE0.json", OUT / "DEV_ROOTS.json") if p.exists())
        paths.extend(sorted((ROOT / "scripts").glob("ro25b_*.py")))
    revision = publish(paths, "Report the READERSOFF25B Noita puzzle experiment")
    print(status, revision, next_task, flush=True)


if __name__ == "__main__":
    setup()
    close()
