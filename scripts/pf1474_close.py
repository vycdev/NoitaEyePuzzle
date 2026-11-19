"""Update the shared ledger and hash repo-local bulk evidence for PROOFSEL."""
import json
from pathlib import Path
import re
import sys

from pf1474_common import OUT, ROOT, WORK, checkpoint, load, pin, setup, write

NOTES = ROOT / "notes"
README = ROOT / "README.md"
MAP = ROOT / "data/research-map.json"
IDEAS = NOTES / "IDEAS.md"
REPORT = "notes/PROOFSEL_20261119.md"
TAG = "<!-- BEGIN_PROOFSEL_1474 -->"
PENDING = {
    1470: ("STRUCTGATE716_20261119.md",
           "The compact clause search and both selectors passed 1/4 fresh 7/16 plants with a clean shuffle."),
    1471: ("W4CLAUSE_20261119.md",
           "Both half-known compact W4 pilots produced zero certificates."),
    1472: ("POOLSEL716_20261119.md",
           "C2 passed 38/67 opened archive views and the same one of three opened 1470 plants as C1. The fresh gate stayed closed."),
    1473: ("W4LADDER_20261119.md",
           "The channelled solver passed one of two plants at each move-type rung. The first miss already occurred under L1249."),
}


def relocate_links(text, source):
    def move(match):
        destination, mark, anchor = match[1].partition("#")
        target = (source.parent / destination).resolve()
        if target.is_relative_to(NOTES):
            relocated = target.relative_to(NOTES)
        elif target.is_relative_to(ROOT):
            relocated = Path("..") / target.relative_to(ROOT)
        else:
            return match[0]
        return f"]({relocated}{mark}{anchor})"

    return re.sub(r"\]\((\.\.?/[^)]+)\)", move, text)


def ledger(entry, observation):
    assert TAG in entry
    text = IDEAS.read_text()
    if TAG not in text:
        text = entry.rstrip() + "\n\n" + text
    data = load(MAP)
    brief = README.read_text()
    node = next(row for row in data["nodes"] if row["id"] == "fg1412-sealed-seven-sixteenths")

    def link(label, report):
        if report not in {row["path"] for row in node["evidence"]}:
            node["evidence"].append(dict(label=label, path=report))

    if REPORT not in {row["path"] for row in node["evidence"]}:
        node["observed"] += " " + observation
        link("Step 1474 exact bounded-distance selector", REPORT)
    files = {}
    folded = OUT / "FOLDED_PENDING.json"
    if folded.exists():
        files = {r["path"]: r for r in load(folded)["files"]}
    pending_briefs = dict(PENDING)
    deletes = []
    for path in sorted((NOTES / "pending").glob("*_IDEAS_ROWS.md")):
        original = path.read_text().strip()
        item = pin(path)
        marker = f"<!-- FOLDED_{path.stem} -->"
        match = re.search(r"step[_ -]?(\d+)", path.stem, re.I)
        step = int(match[1]) if match else None
        if marker not in text:
            fixed = relocate_links(original, path)
            anchor = re.sub(r"[^a-z0-9-]", "-", path.stem.lower()).strip("-")
            text = text.rstrip() + "\n\n" + marker + "\n" + f'<a id="folded-{anchor}"></a>\n' + fixed + "\n"
            heading = fixed.split("\n\n", 2)
            summary = heading[1].replace("\n", " ") if len(heading) > 1 else ""
            if summary and not summary.startswith("|"):
                data["history"].append(dict(date="2026-11-19", summary=f"Step {step} pending Tier 1 rows folded. {summary}"))
        else:
            fixed = relocate_links(original, path)
        if step and step not in pending_briefs:
            report = re.search(r"\[Report\]\(([^)#]+\.md)\)", fixed)
            summary = fixed.split("\n\n", 2)
            if report and len(summary) > 1:
                pending_briefs[step] = (report[1], summary[1].replace("\n", " "))
        files[item["path"]] = item
        deletes.append(path)
    pending_links = []
    for step, (name, description) in sorted(pending_briefs.items()):
        report = f"notes/{name}"
        if not (ROOT / report).is_file():
            continue
        link(f"Step {step} supplied-reader practice", report)
        if f"]({report})" not in brief:
            pending_links.append(f"- **Step {step}.** {description} [Report]({report})")
    if f"]({REPORT})" not in brief:
        pieces = [f"**PROOFSEL, step 1474.** The selector checks for legal texts more than 20 letters "
                  f"from a candidate when C1 abstains. [Report]({REPORT})"]
        if pending_links:
            pieces.append("\n".join(pending_links))
        title, prior = brief.split("\n\n", 1)
        brief = "\n\n".join([title, *pieces, prior])
    if "|2026-11-19 / 1474|" not in brief:
        panel = load(OUT / "STAGE3.json")
        counts = panel["counts"]
        null = "clean shuffle" if panel["null_clean"] else "shuffle rule failed"
        header = "|---|---|---|---|---|\n"
        row = ("|2026-11-19 / 1474|Arm A with C1-P, L1249, 29 cards, supplied F readers|"
               f"7/16 (449/1,027)|Fresh {counts['C1_P']}/4 C1-P and {counts['C1']}/4 C1, {null}|"
               "1,200 s frontier and 600 s per proof|\n")
        brief = brief.replace(header, header + row, 1)
    IDEAS.write_text(text)
    README.write_text(brief)
    MAP.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    write(folded, dict(files=[files[name] for name in sorted(files)],
                       already_folded_at_start=[1470, 1471]))
    for path in deletes:
        path.unlink()


def resources():
    from datetime import datetime

    events = []
    launches = sorted(WORK.rglob("launch.json"))
    reports = []
    for path in launches:
        child = load(path.with_name("child.json"))
        assert child["reaped"] and child["free_bytes"] >= 6*(1 << 30)
        wall = datetime.fromisoformat(child["launched_utc"]).timestamp()
        events.extend(((wall, 1), (wall+child["awake_seconds"], -1)))
        reports.append(child)
    running = peak = 0
    for _, delta in sorted(events):
        running += delta
        peak = max(peak, running)
    # The elapsed interval ends at the watchdog poll. No worker can overlap
    # two subsequent launches in the same synchronous slot.
    assert running == 0 and peak <= 2
    result = dict(solver_children=len(reports), peak_workers=peak,
                  minimum_launch_disk_bytes=min(row["free_bytes"] for row in reports),
                  peak_rss_bytes=max(row["peak_rss_bytes"] for row in reports),
                  watchdog_stops=sum(row["watchdog"] is not None for row in reports),
                  child_failures=sum(row["returncode"] != 0 and not row["watchdog"] for row in reports),
                  all_reaped=True)
    write(OUT / "RESOURCES.json", result)
    return result


def manifest():
    evidence = ["toy_child", "toys.json", "safety", "pilot", "panel"]
    files = []
    for name in evidence:
        target = WORK / name
        if target.is_file():
            files.append(pin(target))
        elif target.is_dir():
            files.extend(pin(path) for path in sorted(target.rglob("*")) if path.is_file())
    write(OUT / "BULK_MANIFEST.json", dict(files=files, regeneration="REPRODUCE.md"))


if __name__ == "__main__":
    setup()
    if sys.argv[1:] == ["manifest"]:
        manifest()
        resources()
    elif len(sys.argv) == 4 and sys.argv[1] == "ledger":
        ledger(Path(sys.argv[2]).read_text(), Path(sys.argv[3]).read_text().strip())
    else:
        raise SystemExit("usage: pf1474_close.py manifest | ledger ENTRY OBSERVATION")
