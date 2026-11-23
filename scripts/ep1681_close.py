"""Check the published puzzle seals and retain reproducible result files."""

import json
import subprocess

from ep1681_run import INPUTS, OUT, ROOT, WORK, checked, pin
from fm1577_common import GIB, awake, read, utc, write


def journal(name):
    path = OUT / f"{name}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def published(path):
    relative = str(path.relative_to(ROOT))
    commit = subprocess.check_output(
        ["git", "log", "-1", "--format=%H", "origin/main", "--", relative],
        cwd=ROOT, text=True, timeout=15).strip()
    assert commit and subprocess.check_output(
        ["git", "show", f"{commit}:{relative}"], cwd=ROOT, timeout=15) == path.read_bytes()
    return commit


def main():
    started = read(OUT / "START.json")
    children, stages = journal("CHILDREN"), journal("STAGES")
    assert all(row["reaped"] for row in children)
    worker_cpu = sum(row["cpu_seconds"] for row in children)
    outer = {"Stage 0 checks", "Stage 1 opened development", "Stage 2 freeze", "Stage 2 input seal",
             "Stage 3 sealed run", "Stage 3 post-seal grade"}
    controller_cpu = sum(row.get("controller_cpu_seconds", 0) for row in stages if row["stage"] in outer)
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    inputs = read(INPUTS)["packets"] if INPUTS.exists() else {}
    packets, answers = [], []
    for row in inputs.values():
        packets.append(row["packet"])
        if "answer" in row:
            answers.append(row["answer"])
            packets.extend(control["packet"] for control in row["controls"].values())
    for spec in (*packets, *answers):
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
    retained = [row for row in files if row not in pruned]
    assert sum(row["bytes"] for row in retained) == total
    write(OUT / "RETENTION.json", dict(utc=utc(), directory=str(WORK.relative_to(ROOT)),
          bytes=total, files=retained, pruned=pruned, pruned_bytes=sum(row["bytes"] for row in pruned)))
    commitments = {name: published(OUT / name) for name in ("FREEZE.json", "INPUT_SEAL.json", "OUTPUT_SEAL.json")
                   if (OUT / name).exists()}
    elapsed = awake() - started["start_awake"]
    assert elapsed < started["cap_seconds"]
    timer = read(OUT / "TIMER_CHECK.json")
    write(OUT / "CLOSEOUT.json", dict(
        utc=utc(), awake_seconds=elapsed, worker_cpu_seconds=worker_cpu, controller_cpu_seconds=controller_cpu,
        measured_cpu_seconds=worker_cpu+controller_cpu,
        interrupted_attempt_cpu_not_measured_upper_bound_seconds=timer["interrupted_en0_awake_upper_bound_seconds"],
        workers_reaped=len(children), watchdog_time_caps=sum(row["status"] == "TIME_CAP" for row in children),
        commitments=commitments, retention=pin(OUT / "RETENTION.json"), retained_bytes=total,
        retained_files=len(retained), sealed_packets=len(packets), sealed_answers=len(answers),
        recovered_prefix_keys=len(list((WORK / "keys").glob("*-recovered-prefix.json"))),
        recovered_full_keys=len(list((WORK / "keys").glob("*-selection.json"))),
        previous_rung_retained=True, owner_eye_gate_credit=0))


if __name__ == "__main__":
    main()
