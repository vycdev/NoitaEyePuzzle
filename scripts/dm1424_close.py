"""Close the DOMAIN43 synthetic practice run from its compact receipts."""
import json
from math import comb
from statistics import median

from dm1424_runtime import GIB, OUT, ROOT, WORK, begin, checkpoint, load, pin, verify_pin, write
from dm1424_stage0 import CASES, CONTROL, HIST

NOTE = ROOT / "notes/DOMAIN43_20261118.md"
PENDING = ROOT / "notes/pending/step1424_IDEAS_ROWS.md"
BULK_REVISION = "b97f98256"
NEXT = ("Test exact repeated-card path constraints on fresh 43-card synthetic roots "
        "to see how much of the joint move information they expose.")


def fmt(value):
    return f"{value:,.1f}".removesuffix(".0")


def decision(run, name):
    if not run["graded"]:
        return "ungraded"
    row = run["selected"][name]
    if row["status"] == "abstain":
        return "abstain"
    if row["correct"] is None:
        return "return (null false accept)"
    return f"return {row['correct']:,}/1,027"


def project(info):
    result = {}
    for case in CASES[:2]:
        rows = info[case]["rows"][1:]
        result[case] = {}
        for label, values in (("75", rows), ("full", [row["full"] for row in rows])):
            result[case][label] = dict(
                median_occurrences=median(row["known_occurrences"] for row in values),
                absent_letters=sum(row["known_occurrences"] == 0 for row in values),
                median_first_use_unobserved_83=median(
                    83 * (82 / 83) ** row["first_use_projected_observations"] for row in values),
                median_last_use_unobserved_83=median(
                    83 * (82 / 83) ** row["last_use_projected_observations"] for row in values))
    n = 83
    catalogue = 1 + 2*comb(n, 3) + 3*comb(n, 4) - 27*(n-2+comb(n-2, 2))
    return result, catalogue


def audit(stage0, stage1, stage2, runs):
    verify_pin(load(HIST / "RESIZE.json")["binary"], WORK / "fast43")
    verify_pin(load(HIST / "STAGE0.json")["observed_29"]["binary"], WORK / "fast29")
    assert stage0["status"] == stage1["status"] == "PASS"
    assert stage2["verdict"] == stage1["verdict"] == "data wall"
    assert stage2["percent"] == stage1["data_wall_fraction"]
    for case in CASES:
        rows = stage1["main"][case]["rows"]
        catalogues = stage0["roots"][case]["catalogue"]
        assert len(rows) == len(catalogues) == 27
        for r, catalogue in zip(rows, catalogues, strict=True):
            assert r["full"]["known_occurrences"] >= r["known_occurrences"]
            assert 1 <= r["c"] <= r["b"] <= r["a"] <= catalogue
            if r["move_occurrences"] == 0:
                assert r["c"] == catalogue
    for run in runs:
        assert run["engine"] == "fast43" and not run["engine_flags"]
        tag = run["label"].removeprefix("RUN_")
        for spec in load(OUT / f"SEAL_{tag}.json")["outputs"]:
            verify_pin(spec)
    launches = [row for line in (OUT / "CLOCK.jsonl").read_text().splitlines()
                if (row := json.loads(line))["label"] == "launch"]
    floor = min(row["checked_free_bytes"] for row in launches)
    assert floor >= 6*GIB
    assert runs[-1]["budget"] == 600 and all(run["budget"] == 1800 for run in runs[:-1])
    return floor


def manifest():
    paths = [p for folder in ("assets", "answers", "inputs", "runs")
             for p in (WORK / folder).iterdir() if p.is_file()]
    paths += [WORK / name for name in ("fast1393.cpp", "fast29.cpp", "fast43.cpp",
                                      "fast29", "fast43", "root29", "root43", "floor29", "floor43")]
    commands = [f'TMPDIR="$PWD/generated/dm1424/tmp" PYTHONDONTWRITEBYTECODE=1 '
                f'~/eyeloop/venv/bin/python -B scripts/dm1424_{name}.py'
                for name in ("stage0", "counts", "pilot", "close")]
    write(OUT / "BULK_MANIFEST.json", dict(
        commands=commands, practice_parent=BULK_REVISION,
        dependencies=["macOS, clang++ with CommonCrypto, Python 3.12 and NumPy",
                      "Step 1423 source and packet pins and its generated/cs1423 practice bulk",
                      "Frozen 1419 selectors and compact 1403/1404 model and threshold pins"],
        working_directory="Use the repository root and a fresh ignored generated/dm1424 directory.",
        seeds=[1315001, 1315004, 1389004003, 1424099],
        historical_clock="dm1424_runtime.py records this run's start. Set a fresh start and free-space sample for a new run.",
        files=[pin(path) for path in sorted(paths)]))


def run():
    begin("STAGE3")
    stage0, stage1, stage2 = (load(OUT / f"STAGE{i}.json") for i in range(3))
    runs = [load(OUT / f"{label}.json") for label in stage2["runs"]]
    minimum_free = audit(stage0, stage1, stage2, runs)
    counts = stage1["main"]
    percent = stage2["percent"]
    known = runs[0]["known"]
    en, fi, null = runs
    projected, catalogue = project(counts)
    start = load(OUT / "START.json")
    accepted = sum(row.get("retained_at_98", 0) > 0 for row in runs[:-1])
    readable = (f"Readable synthetic text appeared on {accepted}/2 plants."
                if accepted else "No readable decode appeared.")
    run_rows = []
    for label, row in zip(("1315001 EN", "1315004 FI", "1424099 null"), runs, strict=True):
        depth = (row.get("planted") or {}).get("expanded_depth", "—")
        first = row.get("first")
        first_time = f"{row['first_certificate_seconds']:.2f} s" if first else "—"
        run_rows.append(
            f"| {label} | {row['budget']:,} | {row['status']} | "
            f"{row['nodes_per_second']:.2f} | {depth} | {row['peak_rss_bytes']/GIB:.3f} | "
            f"{row['certificates']:,} / {row['distinct_certificates']:,} | {first_time} | "
            f"{decision(row, 'R2')} | {decision(row, 'C1')} |")
    tracked = (f"| 43 | L1249, step 1423 resized 1393 | {percent}% ({known:,}/1,027) | "
               f"1,800 s per plant, 600 s null | "
               f"EN {decision(en, 'R2')}, FI {decision(fi, 'R2')}, null {decision(null, 'R2')} |")
    rows = []
    for label, case in zip(("43 EN", "43 FI", "29 FI"), CASES, strict=True):
        row = counts[case]
        medians = " | ".join(fmt(row["medians"][key]) for key in "abc")
        unique = sum(r["c"] == 1 for r in row["rows"][1:])
        changed = sum(r["a"] != r["b"] for r in row["rows"][1:])
        rows.append(f"| {label} | {row['known']:,} | {medians} | {changed}/26 | {unique}/26 |")
    extension = []
    for rung, row in stage1["extensions"].items():
        extension.append(f"| {rung}% | {row['known']:,} | {fmt(row['medians']['a'])} | "
                         f"{fmt(row['medians']['b'])} |")
    chosen_median = stage1["extensions"][str(percent)]["medians"]["a"]
    target = stage1["current_filter_target"]
    en_est, fi_est = (projected[case] for case in CASES[:2])
    null_summary = ("Both rules abstained on the matched null." if stage2["null_pass"]
                    else "The null did not pass the required two-rule abstention check.")
    NOTE.write_text(f"""# DOMAIN43 — step 1424

**Data wall under the frozen rule.** Planted card names left the median move domain unchanged on both 43-card puzzles. Supplying every other true move reduced both medians to one row. The known text therefore carries substantial joint information that the current filter leaves unused. This is a diagnosis of the measured filter and input, with the stronger joint inference question still open.

{readable} {null_summary}

## Exact row counts

| Deck / plant | Known characters | (a) Root | (b) Names supplied | (c) Other moves supplied too | Letters reduced by names | Unique at (c) |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Medians omit the structural identity row. For (a) and (b), we counted all legal catalogue rows through the 1393 root masks. For (c), we replaced one row at a time and replayed the nine known prefixes with the other moves fixed. Every planted row survived. Both rebuilt binaries matched step 1423 byte for byte. The 29-card replay matched all 20,000 branch records. Per-letter occurrences, reset positions and projected move positions are in the receipts. The decision rule was pushed before the floor counts were opened. [Frozen rule](../results/domain43_1424_20261118/VERDICT_RULE.json) · [Per-letter counts](../results/domain43_1424_20261118/STAGE1.json)

| 43-card EN rung | Known characters | (a) | (b) |
|---|---:|---:|---:|
{chr(10).join(extension)}

Today's filter needs more than {percent}% known to reach the {fmt(target)}-row target if it can reach it at all. At {percent}% the median was {chosen_median/target:.1f}× the target, so the frozen fallback used {percent}% for both plants and the suffix shuffle.

## Decode panel

| Run | Budget (s) | Status | Nodes/s | Planted depth | Peak GiB | Certs / distinct texts | First certificate | R2 | C1 |
|---|---:|---|---:|---:|---:|---:|---|---|---|
{chr(10).join(run_rows)}

R2 is primary. C1 is report-only. A return passes at 1,007/1,027 correct characters after independent legal re-encryption of all nine messages. The null preserved the known prefix, suffix histogram and no-repeat condition. These are revealed synthetic practice cases with zero recovery-gate credit.

| Deck | Version | Known fraction | Budget | Result (R2) |
|---|---|---|---|---|
{tracked}

## 83-card estimate

At 75%, expect the wall with today's filter. The 83-card reader spacing leaves {catalogue:,} legal rows for every nonstructural letter before observations. The 43-card plants had median {fmt(en_est['75']['median_occurrences'])} EN and {fmt(fi_est['75']['median_occurrences'])} FI known occurrences per letter, with {en_est['75']['absent_letters']} EN and {fi_est['75']['absent_letters']} FI letters absent. Yet (c) identified 23 EN and 18 FI rows. Using observed reads between a letter's first two moves, a uniform-site projection leaves about {en_est['75']['median_first_use_unobserved_83']:.0f} of 83 positions unobserved for a typical letter in either language. At full text this falls to about {en_est['full']['median_first_use_unobserved_83']:.0f} EN and {fi_est['full']['median_first_use_unobserved_83']:.0f} FI. Repeated-use observations could tighten used rows further. Seven Finnish letters remain absent even at full text. Full text should constrain used rows more strongly, while wide unknown-row domains can persist without better joint propagation. This is an estimate from these practice plants. Position observations are dependent and no 83-card solve was run.

Started {start['start_utc']}. Initial free space {start['initial_free_bytes']/GIB:.2f} GiB. Minimum at launch {minimum_free/GIB:.2f} GiB. [Receipts](../results/domain43_1424_20261118/)

NEXT: {NEXT}
""", encoding="utf-8")
    PENDING.write_text(f"""<!-- BEGIN_DOMAIN43_1424 -->
## Step 1424 — DOMAIN43

The frozen rule classified the 43-card problem as a data wall because supplying card names alone left both median move domains unchanged. Supplying the other true moves pinned most rows, and the {percent}% panel yielded {accepted}/2 plants with readable certificates.

| Tier 1 ID | Hypothesis and test | Result |
|---|---|---|
| 1424-FLOORS | Count exact catalogue support at the 1393 root, with names supplied and with the other true moves supplied, on revealed synthetic practice inputs. | NOTHING for a names-only improvement. EN 288,533 / 288,533 / 1, FI 316,115.5 / 316,115.5 / 1, 29-card control 370 / 370 / 1. |
| 1424-PANEL | Give the unchanged 43-card solver the frozen fallback of {percent}% known after no tested rung reached the 3,700-row target. | EN {decision(en, 'R2')}, FI {decision(fi, 'R2')}, null R2 {decision(null, 'R2')} and C1 {decision(null, 'C1')}. |

| Deck | Version | Known fraction | Budget | Result (R2) |
|---|---|---|---|---|
{tracked}

[Report](../DOMAIN43_20261118.md) · [Receipts](../../results/domain43_1424_20261118/)
<!-- END_DOMAIN43_1424 -->
""", encoding="utf-8")
    manifest()
    checkpoint("STAGE3", status="PASS", note=pin(NOTE), pending=pin(PENDING),
               bulk=pin(OUT / "BULK_MANIFEST.json"), min_launch_free_bytes=minimum_free,
               projected_83=projected, catalogue_rows_83=catalogue,
               readable_plants=accepted, null_pass=stage2["null_pass"])


if __name__ == "__main__":
    run()
