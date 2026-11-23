"""Fold lane handoffs and inventory retained step-1685 practice artifacts."""

from collections import Counter
import json
import re
import sys

from fm1577_common import GIB, awake, read, utc, write
from sl1685_runtime import OUT, ROOT, START, WORK, checkpoint, hard_end, pin


def fold_pending():
    receipt = OUT / "LEDGER_FOLD.json"
    rows = read(receipt)["rows"] if receipt.exists() else []
    seen = {(row["path"], row["sha256"]) for row in rows}
    ledger = ROOT / "notes" / "IDEAS.md"
    content = ledger.read_text()
    pending = sorted((ROOT / "notes" / "pending").glob("*_IDEAS_ROWS.md"))
    sections = []
    for handoff in pending:
        spec = pin(handoff)
        identity = spec["path"], spec["sha256"]
        marker = f"<!-- FOLDED1685 {spec['path']} {spec['sha256']} -->"
        if marker not in content:
            section = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", handoff.read_text().strip())
            sections.append(f"{marker}\n{section}")
        if identity not in seen:
            rows.append(spec | dict(folded_utc=utc()))
            seen.add(identity)
    if pending:
        if sections:
            split = content.find("\n## Daily summary", 1)
            if split < 0:
                split = len(content)
            temp = WORK / "tmp" / "IDEAS.md"
            temp.write_text(content[:split].rstrip() + "\n\n" + "\n\n".join(sections)
                            + "\n\n" + content[split:].lstrip())
            temp.replace(ledger)
        write(receipt, dict(rows=rows, ledger_links_rebased=True))
        for handoff in pending:
            handoff.unlink()
    elif not receipt.exists():
        write(receipt, dict(rows=[], ledger_links_rebased=True))


def retain():
    assert awake() < hard_end()
    paths = [path for path in sorted(WORK.rglob("*")) if path.is_file()]
    size = sum(path.stat().st_size for path in paths)
    disposable = sorted((path for path in paths if
                         path.is_relative_to(WORK / "cache")
                         or path.is_relative_to(WORK / "logs")
                         or path.parent in (WORK / "tmp", WORK / "outputs")
                         and path.suffix in (".hits", ".counts")),
                        key=lambda path: path.stat().st_size, reverse=True)
    pruned = []
    for path in disposable:
        if size <= GIB:
            break
        spec = pin(path)
        path.unlink()
        pruned.append(spec)
        size -= spec["bytes"]
    answers = {}
    if (OUT / "INPUT_SEAL.json").exists() and not (OUT / "GRADE.json").exists():
        answers = {ROOT / row["answer"]["path"]: row["answer"]
                   for row in read(OUT / "INPUT_SEAL.json")["packets"].values() if "answer" in row}
    remaining = [answers[path] if path in answers else pin(path) for path in paths if path.exists()]
    assert size == sum(spec["bytes"] for spec in remaining)
    counts = Counter(str((ROOT / spec["path"]).relative_to(WORK)).split("/", 1)[0]
                     for spec in remaining)
    write(OUT / "RETENTION.json", dict(utc=utc(), bytes=size, files=remaining, removed=pruned,
          files_by_directory=counts, sealed_candidate_packets=152 if (OUT / "INPUT_SEAL.json").exists() else 0,
          crop_keys=sum(spec["path"].endswith("-crop-key.json") for spec in remaining),
          proposals=sum(spec["path"].endswith("-proposal.json") for spec in remaining),
          selected_keys=sum(spec["path"].endswith("-selection.json") for spec in remaining)))
    children = [json.loads(line) for line in (OUT / "CHILDREN.jsonl").read_text().splitlines()]
    launched = [row for row in children if row["launched"]]
    assert all(row["reaped"] for row in launched)
    events = [(row["start_utc"], 1) for row in launched] + [(row["end_utc"], -1) for row in launched]
    active = peak_active = 0
    for _, delta in sorted(events):
        active += delta
        peak_active = max(peak_active, active)
    assert active == 0 and peak_active <= 2
    min_disk = min(row["free_disk_bytes"] for row in launched)
    assert min_disk >= 6 * GIB
    write(OUT / "CLOSEOUT.json", checkpoint("Closeout retention", "COMPLETE",
          start_utc=read(START)["utc"], workers_reaped=sum(row["reaped"] for row in children),
          workers_cpu_seconds=sum(row["cpu_seconds"] for row in children),
          max_concurrent_workers=peak_active, min_free_disk_bytes_before_launch=min_disk,
          peak_child_rss_bytes=max(row["peak_rss_bytes"] for row in children),
          retained_bytes=size, pruned_bytes=sum(spec["bytes"] for spec in pruned),
          retention=pin(OUT / "RETENTION.json")))


if __name__ == "__main__":
    if sys.argv[1] == "retain":
        retain()
    elif sys.argv[1] == "fold":
        fold_pending()
    else:
        raise ValueError(sys.argv[1])
