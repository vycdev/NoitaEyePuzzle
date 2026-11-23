"""Keep replayable evidence and record the practice benchmark status."""

import json
from pathlib import Path
import re
from time import process_time

from fm1577_common import GIB, ROOT, awake, read
from rr1682_run import OUT, START, STOP, WORK, checked, checkpoint, pin

LEDGER = ROOT / "notes/IDEAS.md"
TITLE = "## Step 1682 · RAREROWS29"


def fold(entry):
    assert TITLE in entry
    original = LEDGER.read_text()
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    folded, sections = [], []
    for path in pending:
        spec = pin(path)
        folded.append(spec)
        text = re.sub(r"(?<=\]\()\.\./", "", path.read_text()).strip()
        sections.append(f"<!-- FOLDED1682 {spec['path']} {spec['sha256']} -->\n{text}")
    if TITLE in original:
        if sections:
            divider = original.index("\n## Daily summary", original.index(TITLE))
            original = original[:divider] + "\n" + "\n\n".join(sections) + "\n" + original[divider:]
        text = original
    else:
        text = "\n\n".join([entry.strip(), *sections, original])
    target = WORK / "tmp/IDEAS.md"
    target.write_text(text)
    target.replace(LEDGER)
    for path in pending:
        path.unlink()
    return folded


def close(entry):
    assert awake() < STOP
    checkpoint("CLOSE_START", status="RUNNING")
    results = {n: read(OUT / f"STAGE{n}.json") for n in range(1, 4)}
    inputs = read(OUT / "INPUTS.json")["cases"]
    needed = [item[field] for item in inputs.values() for field in ("packet", "crop", "key")]
    needed.extend(row["found_key"] for pair in results[1]["pairs"] for row in pair.values()
                  if "found_key" in row)
    needed.extend(row["found_key"] for pair in results[2].get("pairs", {}).values()
                  for row in pair.values() if "found_key" in row)
    for spec in needed:
        checked(spec)
    keep = {ROOT / spec["path"] for spec in needed}
    files = [p for p in WORK.rglob("*") if p.is_file() and not p.is_symlink()]
    remaining = sum(p.stat().st_size for p in files)
    selected_sources = {ROOT / row["meta"]["raw"]["path"] for row in read(OUT / "SOURCES.json")["attempts"]
                        if row["status"] == "selected"}
    deleted = []
    for path in files:
        if path.parent == WORK / "sources" and path not in selected_sources:
            spec = pin(path)
            deleted.append(spec)
            path.unlink()
            remaining -= spec["bytes"]
    scratch = [p for p in files if p not in keep and p.is_relative_to(WORK / "tmp")]
    for path in sorted(scratch, key=lambda p: p.stat().st_size, reverse=True):
        if path.stat().st_size <= GIB and remaining <= GIB:
            break
        spec = pin(path)
        deleted.append(spec)
        path.unlink()
        remaining -= spec["bytes"]
    kept = [pin(p) for p in sorted(files) if p.exists()]
    assert sum(spec["bytes"] for spec in kept) == remaining
    checkpoint("RETENTION", status="RECORDED", retained=kept, removed=deleted, retained_bytes=remaining)
    all_runs = [json.loads(line) for line in (OUT / "CHILDREN.jsonl").read_text().splitlines()]
    assert all(row.get("reaped") for row in all_runs if row["launched"])
    cpu = sum(row["cpu_seconds"] for row in all_runs)
    stock_cpu = sum(row["cpu_seconds"] for pair in results[1]["pairs"] for row in pair.values())
    launched = [run for run in all_runs if run["launched"]]
    benchmark = read(ROOT / "results/rung800b_1678_20261123/GRADE.json")
    assert benchmark["benchmark_letters"] == 800 and benchmark["passed"]
    checkpoint("TRACKED_ROW", status="UNCHANGED", date="2026-11-23", step=1682, cards=29,
               version="W4", run_status="COMPLETE", result=results[1]["status"], owner_eye_gate_credit=0,
               benchmark_letters=benchmark["benchmark_letters"], previous_step=1678,
               previous_qualified=benchmark["qualified"], qualified=0, passed=False,
               sealed_panel_plants_scheduled=0, sealed_panel_reads=0, eye_runs=0,
               attempts=[dict(supplied_letters=800, status=results[1]["status"], caps_seconds=900,
                              solver="Step 1652 stock W4 prefix", plants=len(inputs),
                              certified_prefixes=sum("found_key" in row for pair in results[1]["pairs"]
                                                     for row in pair.values()),
                              opened="All twelve practice plants were opened at generation.")],
               stage2_status=results[2]["status"], stage3_status=results[3]["status"],
               precedent="Step 1678 GRADE.json fields and the step 1651 tracked-row fields. Step 1678 had no standalone tracked-row file.")
    folded = fold(entry.read_text())
    checkpoint("CLOSEOUT", status="COMPLETE", started_utc=START["utc"],
               launched_children=len(launched), reaped_children=len(launched),
               minimum_child_free_disk_bytes=min(row["free_disk_bytes"] for row in launched),
               max_child_rss_bytes=max(row["peak_rss_bytes"] for row in launched),
               child_cpu_seconds=cpu, stage1_stock_cpu_seconds=stock_cpu,
               controller_cpu_seconds_through_stage1=results[1]["controller_cpu_seconds"],
               controller_cpu_seconds_through_stage2=results[2].get("controller_cpu_seconds"),
               closeout_process_cpu_seconds=process_time(), pending_folded=folded,
               generated_bytes=remaining, removed_bytes=sum(spec["bytes"] for spec in deleted))


if __name__ == "__main__":
    from sys import argv

    path = Path(argv[-1])
    if argv[1] == "fold":
        for item in fold(path.read_text()):
            print(item)
    else:
        close(path)
