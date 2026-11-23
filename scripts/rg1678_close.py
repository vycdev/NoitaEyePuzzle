"""Verify published commitments, measure CPU use and retain reproducible evidence."""

import json
import subprocess

from fm1577_common import GIB, awake, read, utc, write
from rg1678_run import INPUTS, OUT, ROOT, WORK, checked, pin


def journal(name):
    path = OUT / f"{name}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def main():
    start = read(OUT / "START.json")
    assert awake() < start["start_awake"] + start["cap_seconds"]
    children, stages = journal("CHILDREN"), journal("STAGES")
    assert all(row["reaped"] for row in children)
    worker_cpu = sum(row["cpu_seconds"] for row in children)
    controller_cpu = sum(row.get("controller_cpu_seconds", 0) for row in stages
                         if row["stage"].startswith(("Stage 0 ", "Stage 1 ", "Stage 2 ", "Stage 3 sealed ",
                                                      "Stage 3 post-seal ", "Stage 4 opened ")))
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    inputs = read(INPUTS)["packets"] if INPUTS.exists() else {}
    required = []
    for row in inputs.values():
        required.append(row["packet"])
        if "answer" in row:
            required.append(row["answer"])
            required.extend(control["packet"] for control in row["controls"].values())
    for spec in required:
        checked(spec)
    total = sum(row["bytes"] for row in files)
    pruned = []
    for row in sorted(files, key=lambda item: item["bytes"], reverse=True):
        if total <= GIB:
            break
        path = ROOT / row["path"]
        if path.parent == WORK / "tmp" and path.suffix in {".hits", ".counts", ".log"}:
            path.unlink()
            total -= row["bytes"]
            pruned.append(row)
    commitments = {}
    for name in ("FREEZE.json", "INPUT_SEAL.json", "OUTPUT_SEAL.json"):
        path = OUT / name
        if path.exists():
            rel = str(path.relative_to(ROOT))
            commit = subprocess.check_output(
                ["git", "log", "-1", "--format=%H", "origin/main", "--", rel], cwd=ROOT,
                text=True, timeout=15).strip()
            assert commit and subprocess.check_output(
                ["git", "show", f"{commit}:{rel}"], cwd=ROOT, timeout=15) == path.read_bytes()
            commitments[name] = commit
    pruned_paths = {row["path"] for row in pruned}
    remaining = [row for row in files if row["path"] not in pruned_paths]
    assert sum(row["bytes"] for row in remaining) == total
    write(OUT / "RETENTION.json", dict(directory=str(WORK.relative_to(ROOT)), bytes=total,
          files=remaining, pruned=pruned, pruned_bytes=sum(row["bytes"] for row in pruned)))
    keys = {path.name for path in (WORK / "keys").iterdir() if path.is_file()}
    finish = awake() - start["start_awake"]
    assert finish < start["cap_seconds"]
    write(OUT / "CLOSEOUT.json", dict(
        utc=utc(), awake_seconds=finish, worker_cpu_seconds=worker_cpu,
        controller_cpu_seconds=controller_cpu, measured_cpu_seconds=worker_cpu+controller_cpu,
        prefix_workers=sum(row["label"].endswith("-prefix") for row in children),
        pool_workers=sum(row["label"].endswith("-pool") for row in children),
        workers_reaped=len(children), watchdog_time_caps=sum(row["status"] == "TIME_CAP" for row in children),
        commitments=commitments, retention=pin(OUT / "RETENTION.json"), retained_bytes=total,
        retained_files=len(remaining), sealed_packets=len(required)-sum("answer" in row for row in inputs.values()),
        sealed_answers=sum("answer" in row for row in inputs.values()),
        recovered_prefix_keys=sum(name.endswith("-recovered-prefix.json") for name in keys),
        recovered_full_keys=sum(name.endswith("-selection.json") for name in keys)))


if __name__ == "__main__":
    main()
