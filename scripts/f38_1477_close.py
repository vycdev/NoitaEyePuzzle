"""Record FRONTIER38 resource usage and fold the lane 1 research ledger."""
import argparse
from datetime import datetime
import json
import re

from f38_1477_run import OUT, ROOT, WORK, checkpoint, load, pin, setup, write
from pf1474_close import relocate_links

NOTES = ROOT / "notes"
MARKER = "<!-- BEGIN_FRONTIER38_1477 -->"
REPORT = "notes/FRONTIER38_20261119.md"


def resources():
    files = [pin(path) for path in sorted(WORK.rglob("*"))
             if path.is_file() and path.name != ".gitignore"
             and "cache" not in path.relative_to(WORK).parts
             and "tmp" not in path.relative_to(WORK).parts]
    write(OUT / "BULK_MANIFEST.json", dict(files=files, regeneration="REPRODUCE.md"))
    events, children = [], []
    for path in sorted(WORK.rglob("launch.json")):
        parent = path.parent
        started = datetime.fromisoformat(load(path)["launched_utc"]).timestamp()
        if not (parent / "child.json").exists():
            assert parent == WORK / "replay/solver/en1/frontier"
            early = load(OUT / "STAGE0_ADAPTER_INITIAL.json")
            finished = datetime.fromisoformat(early["utc"]).timestamp()
            launch = load(path)
            correction = load(OUT / "STAGE0_ADAPTER_CORRECTION.json")["aborted_replay"]
            assert correction["reaped_by"] == "pf1474_common.Child.stop"
            child = dict(launch, awake_seconds=finished-started,
                         peak_rss_bytes=correction["last_native_sample_rss_bytes"],
                         reaped=True, watchdog=None, controller_stopped=True)
        else:
            child = load(parent / "child.json")
        assert child["reaped"] and child["free_bytes"] >= 6*(1 << 30)
        events.extend(((started, 1), (started + child["awake_seconds"], -1)))
        children.append(child)
    active = workers = 0
    for _, delta in sorted(events):
        active += delta
        workers = max(workers, active)
    assert active == 0 and workers <= 2
    checkpoint("RESOURCES", solver_children=len(children), peak_workers=workers,
               all_reaped=True, minimum_launch_disk_bytes=min(row["free_bytes"] for row in children),
               peak_recorded_rss_bytes=max(row["peak_rss_bytes"] for row in children),
               rss_stops=sum(row["watchdog"] == "RSS_4_GiB" for row in children),
               time_watchdogs=sum(row["watchdog"] == "AWAKE_TIMEOUT" for row in children),
               controller_stops=sum(bool(row.get("controller_stopped")) for row in children))


def fold(entry=None):
    ledger = NOTES / "IDEAS.md"
    body = ledger.read_text()
    if entry is not None and MARKER not in body:
        assert MARKER in entry
        body = entry.rstrip() + "\n\n" + body
    receipt = OUT / "FOLDED_PENDING.json"
    records = {item["path"]: item for item in load(receipt)["files"]} if receipt.exists() else {}
    remove = sorted((NOTES / "pending").glob("*_IDEAS_ROWS.md"))
    for path in remove:
        marker = f"<!-- FOLDED_{path.stem} -->"
        if marker not in body:
            anchor = re.sub(r"[^a-z0-9-]", "-", path.stem.lower()).strip("-")
            folded = relocate_links(path.read_text().strip(), path)
            body = f'{body.rstrip()}\n\n{marker}\n<a id="folded-{anchor}"></a>\n{folded}\n'
        item = pin(path)
        records[item["path"]] = item
    ledger.write_text(body)
    write(receipt, dict(files=[records[path] for path in sorted(records)]))
    for path in remove:
        path.unlink()


def map_link(observation):
    path = ROOT / "data/research-map.json"
    research = load(path)
    node = next(row for row in research["nodes"] if row["id"] == "fg1412-sealed-seven-sixteenths")
    if not any(item["path"] == REPORT for item in node["evidence"]):
        node["evidence"].append(dict(label="Step 1477 three-eighths frontier practice", path=REPORT))
        node["observed"] += " " + observation.strip()
        path.write_text(json.dumps(research, indent=2, ensure_ascii=False) + "\n")


def main():
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("resources", "ledger", "fold"))
    parser.add_argument("entry", type=Path, nargs="?")
    parser.add_argument("observation", type=Path, nargs="?")
    args = parser.parse_args()
    setup()
    if args.action == "resources":
        resources()
    elif args.action == "ledger":
        fold(args.entry.read_text())
        map_link(args.observation.read_text())
    else:
        fold()


if __name__ == "__main__":
    main()
