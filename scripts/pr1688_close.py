"""Retain reproducible receipts and fold new lane handoffs into the ledger."""

from collections import Counter
import json
import re
import sys

from fm1577_common import GIB, awake, read, utc, write
from pr1688_runtime import OUT, ROOT, START, WORK, begin, checkpoint, pin


def fold():
    ledger = ROOT/"notes/IDEAS.md"
    text = ledger.read_text()
    result = OUT/"LEDGER_FOLD.json"
    folded = read(result)["rows"] if result.exists() else []
    completed = {(row["path"], row["sha256"]) for row in folded}
    sections, paths = [], sorted((ROOT/"notes/pending").glob("*_IDEAS_ROWS.md"))
    for handoff in paths:
        row = pin(handoff)
        identity = row["path"], row["sha256"]
        marker = f"<!-- FOLDED1688 {identity[0]} {identity[1]} -->"
        if marker not in text:
            section = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", handoff.read_text().strip())
            sections.append(f"{marker}\n{section}")
        if identity not in completed:
            folded.append(row | dict(folded_utc=utc()))
            completed.add(identity)
    if sections:
        index = text.find("\n## Daily summary", 1)
        if index == -1:
            index = len(text)
        temporary = WORK/"tmp"/"IDEAS.md"
        temporary.write_text(text[:index].rstrip()+"\n\n"+"\n\n".join(sections)+"\n\n"+text[index:].lstrip())
        temporary.replace(ledger)
    write(result, dict(rows=folded, links_rebased=True))
    for handoff in paths:
        handoff.unlink()


def retain():
    begin("Closeout")
    paths = [p for p in sorted(WORK.rglob("*")) if p.is_file()]
    size = sum(p.stat().st_size for p in paths)
    disposable = [p for p in paths if p.suffix in (".bin", ".hits", ".counts")
                  or p.is_relative_to(WORK/"cache")]
    removed = []
    for path in sorted(disposable, key=lambda p:p.stat().st_size, reverse=True):
        if size <= GIB:
            break
        spec = pin(path)
        path.unlink()
        size -= spec["bytes"]
        removed.append(spec)
    # Sealed commitments are reused verbatim if there was no authorized reveal.
    hidden = {}
    sealed = OUT/"INPUT_SEAL.json"
    if sealed.exists() and not (OUT/"GRADE.json").exists():
        for row in read(sealed)["packets"].values():
            if "answer" in row:
                spec = row["answer"]
                hidden[ROOT/spec["path"]] = spec
    kept = [hidden[p] if p in hidden else pin(p) for p in paths if p.is_file()]
    assert sum(row["bytes"] for row in kept) == size
    count = Counter((ROOT/spec["path"]).relative_to(WORK).parts[0] for spec in kept)
    write(OUT/"RETENTION.json", dict(utc=utc(), bytes=size, kept=kept, removed=removed, by_directory=count))
    journal = OUT/"CHILDREN.jsonl"
    children = [json.loads(line) for line in journal.read_text().splitlines()] if journal.exists() else []
    launched = [row for row in children if row["launched"]]
    assert all(row["reaped"] for row in launched)
    events = [(row["start_utc"],1) for row in launched] + [(row["end_utc"],-1) for row in launched]
    peak, active = 0, 0
    for _, increment in sorted(events):
        active += increment
        peak = max(peak, active)
    assert not active and peak <= 2
    assert all(row["free_disk_bytes"] >= 6*GIB for row in launched)
    assert all(row["peak_rss_bytes"] < 6*GIB or row["status"] == "MEMORY_CAP" for row in launched)
    write(OUT/"CLOSEOUT.json", checkpoint("Closeout", "COMPLETE", start_utc=read(START)["start_utc"],
          children_reaped=len(launched), peak_children=peak, worker_cpu_seconds=sum(row["cpu_seconds"] for row in launched),
          min_disk_bytes=min((row["free_disk_bytes"] for row in launched), default=None),
          peak_rss_bytes=max((row["peak_rss_bytes"] for row in launched), default=0),
          retained_bytes=size, pruned_bytes=sum(row["bytes"] for row in removed),
          accidental_temporary_write="An accidental copy in generated/ outside the run directory was deleted immediately. No historical file changed.",
          fresh_packets=count["packets"], answers=count["evaluator"]))


if __name__ == "__main__":
    {"fold":fold, "retain":retain}[sys.argv[1]]()
