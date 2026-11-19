"""Fold pending lane handoffs and update the existing 7/16 map node."""
import json
from pathlib import Path
import re
import sys

from fe1469_run import OUT, ROOT, WORK, load, pin, write

NOTES = ROOT / "notes"
IDEAS = NOTES / "IDEAS.md"
REPORT = "notes/FRONTENTRY_20261119.md"
TAG = "<!-- BEGIN_FRONTENTRY_1469 -->"
MAP = ROOT / "data/research-map.json"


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


def fold(entry, observation):
    ledger = IDEAS.read_text()
    if TAG not in ledger:
        assert TAG in entry
        ledger = entry.rstrip() + "\n\n" + ledger
    project_map = load(MAP)
    node = next(row for row in project_map["nodes"] if row["id"] == "fg1412-sealed-seven-sixteenths")
    if REPORT not in {row["path"] for row in node["evidence"]}:
        node["observed"] += " " + observation.strip()
        node["evidence"].append(dict(label="Step 1469 frontier entry and shallow-share practice", path=REPORT))

    receipt = OUT / "FOLDED_PENDING.json"
    previous = load(receipt)["files"] if receipt.exists() else []
    additions = {}
    deletions = []
    for path in sorted((NOTES / "pending").glob("*_IDEAS_ROWS.md")):
        original = path.read_text().strip()
        item = pin(path)
        step = re.search(r"step[_ -]?(\d+)", path.stem, re.IGNORECASE)
        label = f"Step {step[1]} pending Tier 1 rows" if step else path.stem
        marker = f"<!-- FOLDED_{path.stem} -->"
        anchor = re.sub(r"[^a-z0-9-]", "-", path.stem.lower()).strip("-")
        if marker not in ledger:
            content = relocate_links(original, path)
            ledger = (ledger.rstrip() + "\n\n" + marker + "\n" +
                      f'<a id="folded-{anchor}"></a>\n' + content + "\n")
            heading_removed = original.split("\n\n", 2)
            summary = heading_removed[1] if len(heading_removed) > 1 else ""
            if summary and not summary.startswith("|"):
                project_map["history"].append(dict(date="2026-11-19",
                                                   summary=f"{label} folded. {summary}"))
        additions[item["path"]] = item
        deletions.append(path)
    if deletions and not any(row["path"] == "notes/IDEAS.md" for row in node["evidence"]):
        node["evidence"].append(dict(label="Tier 1 handoffs folded into the research ledger", path="notes/IDEAS.md"))

    IDEAS.write_text(ledger)
    MAP.write_text(json.dumps(project_map, indent=2, ensure_ascii=False) + "\n")
    merged = {item["path"]: item for item in previous} | additions
    write(receipt, dict(files=[merged[path] for path in sorted(merged)]))
    for path in deletions:
        path.unlink()


def manifest():
    directories = ["build", "stage0", "stage1", "toys", "stage2", "stage2_optional", "panel"]
    files = [pin(path) for name in directories for path in sorted((WORK / name).rglob("*"))
             if path.is_file()]
    write(OUT / "BULK_MANIFEST.json", dict(files=files, regenerate="REPRODUCE.md"))


if __name__ == "__main__":
    if sys.argv[1:] == ["manifest"]:
        manifest()
    elif len(sys.argv) == 4 and sys.argv[1] == "fold":
        fold(Path(sys.argv[2]).read_text(), Path(sys.argv[3]).read_text())
    else:
        raise SystemExit("usage: fe1469_close.py manifest | fold ENTRY OBSERVATION")
