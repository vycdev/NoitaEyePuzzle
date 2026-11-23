"""Verify the task's retained files and total the measured worker and controller CPU."""

import json
import subprocess

from fm1577_common import awake, read, utc, write
from rg1676_run import OUT, ROOT, WORK, pin

STAGE_NAMES = {
    "Stage 0 checks", "Stage 1 opened development", "Stage 2 freeze",
    "Stage 3 sealed packet draw", "Stage 4 sealed solver", "Stage 4 post-seal evaluator",
}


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
                         if row["stage"] in STAGE_NAMES)
    sealed = OUT / "INPUT_SEAL.json"
    retained = sorted(path for path in WORK.rglob("*") if path.is_file())
    files = [pin(path) for path in retained]
    by_path = {row["path"]: row for row in files}
    inputs = read(sealed)["packets"] if sealed.exists() else {}
    input_files = [row["packet"] for row in inputs.values()]
    for row in inputs.values():
        if "shelf" in row:
            input_files.extend(control["packet"] for body in row["shelf"] for control in body.values())
            assert by_path[row["answer"]["path"]] == row["answer"]
    assert all(by_path[row["path"]] == row for row in input_files)
    total = sum(row["bytes"] for row in files)
    pruned = []
    for row in sorted(files, key=lambda item: item["bytes"], reverse=True):
        if total <= 1 << 30:
            break
        path = ROOT / row["path"]
        if path.parent == WORK / "tmp" and path.suffix in {".hits", ".counts"}:
            path.unlink()
            total -= row["bytes"]
            pruned.append(row)

    commitments = {}
    for name in ("FREEZE.json", "INPUT_SEAL.json", "OUTPUT_SEAL.json"):
        path = OUT / name
        if path.exists():
            rel = str(path.relative_to(ROOT))
            commit = subprocess.check_output(
                ["git", "log", "-1", "--format=%H", "origin/main", "--", rel],
                cwd=ROOT, text=True, timeout=15).strip()
            assert commit and subprocess.check_output(
                ["git", "show", f"{commit}:{rel}"], cwd=ROOT, timeout=15) == path.read_bytes()
            commitments[name] = commit
    removed = {row["path"] for row in pruned}
    remaining_files = [row for row in files if row["path"] not in removed]
    assert sum(row["bytes"] for row in remaining_files) == total
    write(OUT / "RETENTION.json", dict(path=str(WORK.relative_to(ROOT)), bytes=total,
          files=remaining_files, pruned=pruned, pruned_bytes=sum(row["bytes"] for row in pruned)))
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
        retained_files=len(remaining_files), fresh_packets=len(input_files),
        fresh_answers=sum(name.endswith(".answer.json") for name in keys),
        recovered_prefix_keys=sum(name.endswith("-recovered-prefix.json") for name in keys),
        recovered_full_keys=sum(name.endswith("-selection.json") for name in keys)))


if __name__ == "__main__":
    main()
