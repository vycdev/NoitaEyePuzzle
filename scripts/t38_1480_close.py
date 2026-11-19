"""Close out TRACE38, including archive sizes, resource checks and the lane 1 ledger."""
from datetime import datetime
from pathlib import Path
import json

from t38_1480_run import OUT, ROOT, WORK, checkpoint, control, load, pin, write


def resources():
    artifacts = []
    events = []
    children = []
    for file in sorted(WORK.rglob("*")):
        relative = file.relative_to(WORK)
        if not file.is_file() or file.name == ".gitignore" or {"cache", "tmp"} & set(relative.parts):
            continue
        artifacts.append(pin(file))
        if file.name == "launch.json":
            child = load(file.with_name("child.json"))
            assert child["free_bytes"] >= 6 << 30 and child["reaped"], file
            started = datetime.fromisoformat(child["launched_utc"]).timestamp()
            events.extend(((started, 1), (started + child["awake_seconds"], -1)))
            children.append(child)
    write(OUT / "BULK_MANIFEST.json", dict(files=artifacts, reproduction="REPRODUCE.md"))
    live, peak = 0, 0
    for _, delta in sorted(events):
        live += delta
        peak = max(peak, live)
    assert peak <= 2 and live == 0
    checkpoint("RESOURCES", children=len(children), peak_workers=peak, all_reaped=True,
               peak_rss=max((c["peak_rss_bytes"] for c in children), default=0),
               minimum_launch_free_bytes=min((c["free_bytes"] for c in children), default=None),
               watchdogs=[dict(reason=c["watchdog"], command=c["argv"])
                          for c in children if c["watchdog"]])


def ledger(entry, observation):
    import f38_1477_close as previous

    previous.OUT = OUT
    previous.MARKER = "<!-- BEGIN_TRACE38_1480 -->"
    previous.REPORT = "notes/TRACE38_20261119.md"
    previous.fold(entry.read_text())
    path = ROOT / "data/research-map.json"
    data = load(path)
    node = next(row for row in data["nodes"] if row["id"] == "fg1412-sealed-seven-sixteenths")
    if not any(item["path"] == previous.REPORT for item in node["evidence"]):
        node["evidence"].append(dict(label="Step 1480 three-eighths frontier trace", path=previous.REPORT))
        node["observed"] += " " + observation.read_text().strip()
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("resources", "ledger"))
    parser.add_argument("entry", type=Path, nargs="?")
    parser.add_argument("observation", type=Path, nargs="?")
    args = parser.parse_args()
    control.setup()
    if args.action == "resources":
        resources()
    else:
        ledger(args.entry, args.observation)
