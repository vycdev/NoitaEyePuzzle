"""Keep the practice receipts and fold lane handoffs into the shared ledger."""

from collections import Counter
import json
import re
import sys

from fm1577_common import GIB, read, utc, write
from ps1690_runtime import OUT, ROOT, START, WORK, checkpoint, pin


def fold():
    ledger = ROOT/"notes/IDEAS.md"
    text = ledger.read_text()
    output = OUT/"LEDGER_FOLD.json"
    records = read(output)["rows"] if output.is_file() else []
    recorded = {(item["path"], item["sha256"]) for item in records}
    incoming = sorted((ROOT/"notes/pending").glob("*_IDEAS_ROWS.md"))
    chunks = []
    for path in incoming:
        spec = pin(path)
        marker = f"<!-- FOLDED1690 {spec['path']} {spec['sha256']} -->"
        if marker not in text:
            body = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", path.read_text().strip())
            chunks.append(marker + "\n" + body)
        if (spec["path"], spec["sha256"]) not in recorded:
            records.append(spec | dict(folded_utc=utc()))
    if chunks:
        destination = text.find("\n## Daily summary", 1)
        if destination == -1:
            destination = len(text)
        updated = text[:destination].rstrip() + "\n\n" + "\n\n".join(chunks) + "\n\n" + text[destination:].lstrip()
        temporary = WORK/"tmp/IDEAS.md"
        temporary.write_text(updated)
        temporary.replace(ledger)
    write(output, dict(rows=records))
    for path in incoming:
        path.unlink()


def retain():
    paths = sorted(p for p in WORK.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in paths)
    removed = []
    disposable = [p for p in paths if p.suffix in (".bin", ".hits", ".counts", ".pool") or
                  p.is_relative_to(WORK/"cache")]
    for path in sorted(disposable, key=lambda item:item.stat().st_size, reverse=True):
        if total <= GIB:
            break
        receipt = pin(path)
        path.unlink()
        removed.append(receipt)
        total -= receipt["bytes"]
    hidden = {}
    if (OUT/"INPUT_SEAL.json").exists() and not (OUT/"GRADE.json").exists():
        for label, row in read(OUT/"INPUT_SEAL.json")["packets"].items():
            if "answer" in row:
                spec = row["answer"]
                hidden[ROOT/spec["path"]] = spec
    kept = [hidden[path] if path in hidden else pin(path) for path in paths if path.is_file()]
    assert sum(item["bytes"] for item in kept) == total
    counts = Counter((ROOT/item["path"]).relative_to(WORK).parts[0] for item in kept)
    write(OUT/"RETENTION.json", dict(utc=utc(), kept_bytes=total, by_directory=counts, kept=kept, pruned=removed))
    journal = OUT/"CHILDREN.jsonl"
    rows = [json.loads(line) for line in journal.read_text().splitlines()] if journal.is_file() else []
    launched = [row for row in rows if row["launched"]]
    events = sorted([(row["start_utc"], 1) for row in launched] + [(row["end_utc"], -1) for row in launched])
    active = peak = 0
    for _, delta in events:
        active += delta
        peak = max(peak, active)
    assert not active and peak <= 2 and all(item["reaped"] for item in launched)
    assert all(item["free_disk_bytes"] >= 6*GIB for item in launched)
    write(OUT/"CLOSEOUT.json", checkpoint("Closeout", "COMPLETE", start_utc=read(START)["start_utc"],
          peak_workers=peak, children_reaped=len(launched),
          child_cpu_seconds=sum(row["cpu_seconds"] for row in launched),
          peak_child_rss_bytes=max((row["peak_rss_bytes"] for row in launched), default=0),
          min_child_free_disk_bytes=min((row["free_disk_bytes"] for row in launched), default=None),
          retained_bytes=total, pruned_bytes=sum(row["bytes"] for row in removed),
          retained_packets=counts["packets"], retained_answers=counts["evaluator"],
          retained_crop_keys=sum(p.name.endswith("-crop-key.json") for p in (WORK/"keys").iterdir()),
          retained_selected_keys=sum(p.name.endswith("-selection.json") for p in (WORK/"keys").iterdir())))


if __name__ == "__main__":
    {"fold":fold, "retain":retain}[sys.argv[1]]()
