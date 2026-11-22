"""Choose a toy-exact memory remedy from the matched screens and pin execution."""
from importlib.metadata import version
from pathlib import Path
import sys

import pf1474_select
import pysolvers

import sf1593_run
import sf1593_toys
import sf1593_worker
from cf1583_pins import pin
from fm1577_common import ROOT, awake, read, write
from sf1593_pins import FIRST, OUT, PREVIOUS, WORK, checkpoint, prior_location, verify
from sf1593_screen import closed, stage1_deadline


def result(name):
    stem = "restart-retry-screen" if name == "restart" and (OUT / "SCREEN_restart_INITIAL.json").exists() else f"{name}-screen"
    raw = read(WORK / "outputs" / f"{stem}.json")
    screen = read(OUT / f"SCREEN_{name}.json")
    runs = [read(path) for path in sorted(OUT.glob(f"RUN_{stem}*.json"))]
    cpu = sum(row["cpu_seconds"] for row in runs)
    return dict(screen=screen, runs=runs, raw=raw, nodes_closed=closed(raw), cpu=cpu)


def memory_at(result, discoveries):
    if not discoveries:
        return result["screen"]["peak_rss_bytes"]
    record = next(row for row in result["raw"]["certificates"] if row["discovery"] == discoveries)
    offset, previous_peak = 0.0, 0
    for row in result["runs"]:
        end = offset + row["elapsed_awake_seconds"]
        if record["seconds"] <= end:
            return max(previous_peak, record["peak_rss_bytes"])
        previous_peak = max(previous_peak, row["peak_rss_bytes"])
        offset = end
    raise RuntimeError("discovery outside screen trace")


def select(alloc, restart):
    passing = [name for name, data in (("R-alloc", alloc), ("R-restart", restart))
               if data["screen"]["status"] == "PASS"]
    if not passing:
        return None, dict(rule="Neither remedy completed a 300-second screen below 4 GiB.")
    if len(passing) == 1:
        return passing[0], dict(rule="Only this remedy completed a 300-second screen below 4 GiB.")
    common = min(r["screen"]["texts_found"] for r in (alloc, restart))
    same_progress = ((alloc["nodes_closed"], alloc["screen"]["texts_found"]) ==
                     (restart["nodes_closed"], restart["screen"]["texts_found"]))
    if same_progress:
        measured = [r["screen"]["peak_rss_bytes"] for r in (alloc, restart)]
        rule = "Peak RSS over 300 seconds at equal closed-node and text counts."
    else:
        measured = [memory_at(r, common) for r in (alloc, restart)]
        rule = "Peak RSS through the last common discovery, using full-screen RSS if neither found a text."
    winner = min(zip(measured, (alloc, restart), passing),
                 key=lambda row: (row[0], -row[1]["screen"]["texts_per_cpu_second"], row[2]))[2]
    return winner, dict(rule=rule, common_discoveries=common, comparison_bytes=dict(zip(passing, measured)))


def main():
    assert awake() < stage1_deadline()
    for name in ("alloc", "restart"):
        data = read(OUT / f"TOYS_{name}.json")
        assert data["status"] == "PASS" and (data["cases"], data["impossible"]) == (84, 34)
    alloc, restart = (result(name) for name in ("alloc", "restart"))
    assert all(0 <= data["nodes_closed"] and data["screen"]["peak_rss_bytes"] > 0 for data in (alloc, restart))
    remedy, selection = select(alloc, restart)
    if remedy is None:
        checkpoint("STAGE1", status="STEER-MEMORY", selection=selection)
        return
    old_pool = prior_location(Path("outputs/dev-en-899-steer-en-c1-pool.json"))
    archive = sf1593_run.ARCHIVED_UNION
    write(archive, {"certificates": read(old_pool)})
    plan = OUT / "PLAN.md"
    template = plan.read_text()
    assert template.count("REMEDY_PENDING") == 1
    plan.write_text(template.replace("REMEDY_PENDING", remedy))
    source = {Path(m.__file__) for m in tuple(sys.modules.values())
              if getattr(m, "__file__", None) and Path(m.__file__).is_relative_to(ROOT / "scripts")}
    source.update((ROOT / "scripts").glob("sf1593_*.py"))
    pinned = read(OUT / "STAGE0_PRECHECK.json")
    receipts = [OUT / f"{name}.json" for name in
                ("START", "STAGE0", "STAGE0_PRECHECK", "TOYS_alloc", "TOYS_restart", "SCREEN_alloc", "SCREEN_restart")]
    receipts.extend((FIRST / "STAGE0.json", PREVIOUS / "MASK_960.json", PREVIOUS / "RETENTION.json",
                     PREVIOUS / "SCORER_1520.json",
                     ROOT / "results/freemove29_1577_20261122/STAGE0.json"))
    copies = [verify(prior_location((ROOT / spec["path"]).relative_to(WORK)), spec)
              for spec in pinned["copies"]]
    if (OUT / "ARCHIVE_LAYOUT.json").exists():
        receipts.append(OUT / "ARCHIVE_LAYOUT.json")
    if (OUT / "SCREEN_restart_INITIAL.json").exists():
        receipts.append(OUT / "SCREEN_restart_INITIAL.json")
    comparison = {name: dict(nodes_closed=row["nodes_closed"], cpu_seconds=row["cpu"],
                             peak_rss_bytes=row["screen"]["peak_rss_bytes"], texts=row["screen"]["texts_found"])
                  for name, row in (("R-alloc", alloc), ("R-restart", restart))}
    p = Path("/Users/vycdev/code/NoitaEyePuzzle-lane2/results/freelean29_1591_20261122")
    setting_context = [pin(p / f"{name}.json") for name in ("STAGE0", "STAGE0_ALLOCATOR")]
    checkpoint("STAGE1", status="FROZEN", remedy=remedy, selection=selection, comparison=comparison,
               plan=pin(plan), pins=[*copies, pin(archive), *map(pin, receipts)],
               source=[pin(path) for path in sorted(source)],
               setting_context=setting_context,
               versions=dict(python=sys.version, numpy=version("numpy"), sat=version("python-sat"),
                             native=pin(Path(pysolvers.__file__))))


if __name__ == "__main__":
    main()
