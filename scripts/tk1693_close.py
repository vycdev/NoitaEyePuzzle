"""Fold lane handoffs and record the retained run artifacts."""

from collections import Counter
import json
import re

from tk1693_runtime import OUT, ROOT, START, WORK, checkpoint, pin
from fm1577_common import GIB, read, utc, write


def fold():
    ledger = ROOT/"notes/IDEAS.md"
    text = ledger.read_text()
    receipt = OUT/"LEDGER_FOLD.json"
    records = read(receipt)["rows"] if receipt.is_file() else []
    seen = {(r["path"], r["sha256"]) for r in records}
    pending = sorted((ROOT/"notes/pending").glob("*_IDEAS_ROWS.md"))
    sections = []
    for path in pending:
        spec = pin(path)
        marker = f"<!-- FOLDED1693 {spec['path']} {spec['sha256']} -->"
        if marker not in text:
            body = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", path.read_text().strip())
            sections.append(marker+"\n"+body)
        if (spec["path"], spec["sha256"]) not in seen:
            records.append(spec | dict(folded_utc=utc()))
    if sections:
        insertion = text.find("\n## Daily summary", 1)
        if insertion < 0:
            insertion = len(text)
        temp = WORK/"tmp/IDEAS.md"
        temp.write_text(text[:insertion].rstrip()+"\n\n"+"\n\n".join(sections)+"\n\n"+text[insertion:].lstrip())
        temp.replace(ledger)
    write(receipt, dict(rows=records))
    for path in pending:
        path.unlink()


def retain():
    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    evaluator = WORK/"evaluator/INDEX.json"
    sealed = {ROOT/spec["path"]:spec for spec in read(evaluator).values()} if evaluator.is_file() else {}
    own_bulk = (".bin", ".hits", ".one", ".pool", ".counts", ".members")
    removed = []
    for path in files:
        if path.suffix in own_bulk or path.is_relative_to(WORK/"cache"):
            removed.append(pin(path))
            path.unlink()
    kept = [sealed[path] if path in sealed else pin(path) for path in files if path.is_file()]
    groups = Counter((ROOT/spec["path"]).relative_to(WORK).parts[0] for spec in kept)
    size = sum(spec["bytes"] for spec in kept)
    assert size < GIB, size
    write(OUT/"RETENTION.json", dict(utc=utc(), kept_bytes=size, by_directory=groups, kept=kept, pruned=removed,
        selected_keys=sorted(str(path.relative_to(ROOT)) for path in (WORK/"keys").glob("*-selection.json")),
        sealed_packets=sorted(str(path.relative_to(ROOT)) for path in (WORK/"packets").glob("sealed-*.json"))))
    launches = [json.loads(row) for row in (OUT/"CHILDREN.jsonl").read_text().splitlines()]
    jobs = [j for j in launches if j["launched"]]
    activity = sorted([(r["start_utc"], 1) for r in jobs] + [(r["end_utc"], -1) for r in jobs])
    live = peak = 0
    for _, delta in activity:
        live += delta
        peak = max(peak, live)
    assert not live and peak <= 2 and all(r["reaped"] for r in jobs)
    assert all(r["free_disk_bytes"] >= 6*GIB for r in jobs)
    write(OUT/"CLOSEOUT.json", checkpoint("Closeout", "COMPLETE", start_utc=read(START)["start_utc"],
          peak_workers=peak, children_reaped=len(jobs), child_cpu_seconds=sum(r["cpu_seconds"] for r in jobs),
          peak_child_rss_bytes=max((r["peak_rss_bytes"] for r in jobs), default=0),
          min_child_free_disk_bytes=min((r["free_disk_bytes"] for r in jobs), default=None),
          retained_bytes=size, pruned_bytes=sum(r["bytes"] for r in removed),
          selected_keys=sum(s["path"].endswith("-selection.json") for s in kept),
          sealed_packets=sum("/packets/sealed-" in s["path"] for s in kept)))


if __name__ == "__main__":
    fold()
    retain()
