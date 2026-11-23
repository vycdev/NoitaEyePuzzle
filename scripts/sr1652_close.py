"""Checkpoint retained practice material and publish only step 1652 files."""

import json
from shutil import disk_usage
import subprocess
import sys

from fm1577_common import GIB, awake, utc, write
from sr1652_runtime import OUT, ROOT, START, STOP, WORK, cpu_children, pin, stage


def receipts():
    workers = [json.loads(line) for line in (OUT / "CHILDREN.jsonl").read_text().splitlines()]
    temporary = WORK / "tmp"
    before = sum(path.stat().st_size for path in temporary.iterdir() if path.is_file())
    removed = 0
    if before > GIB:
        streams = sorted(temporary.glob("*-pool-output.hits"),
                         key=lambda path: path.stat().st_size, reverse=True)
        for path in streams:
            if before-removed <= GIB:
                break
            removed += path.stat().st_size
            path.unlink()
    retained = [pin(path) for folder in ("packets", "keys", "sources")
                for path in sorted((WORK / folder).iterdir()) if path.is_file()]
    if (WORK / "FREEZE.json").exists():
        retained.append(pin(WORK / "FREEZE.json"))
    write(OUT / "RETENTION.json", dict(files=retained, scratch_bytes_before=before,
                                      scratch_bytes_deleted=removed, scratch_bytes_after=before-removed,
                                      contains_trial_packets=(OUT / "INPUT_SEAL.json").exists()))
    children = {kind: sum(worker["cpu_seconds"] for worker in workers if predicate(worker["label"]))
                for kind, predicate in (
                    ("prefix", lambda label: label.endswith("-prefix")),
                    ("pool", lambda label: label.endswith("-pool")),
                    ("all", lambda label: True))}
    write(OUT / "CLOSEOUT.json", dict(utc=utc(), elapsed_awake_seconds=awake()-START["start_awake"],
                                    remaining_awake_seconds=STOP-awake(), children=len(workers),
                                    reaped_children=sum(row["reaped"] for row in workers),
                                    child_cpu_seconds=children, one_worker=True,
                                    minimum_free_bytes_before_child=min(row["free_disk_bytes"] for row in workers),
                                    trial_packet_location=str(WORK.relative_to(ROOT)) if (OUT/"INPUT_SEAL.json").exists()
                                    else None))


def git_run(label, command, allow_error=False):
    free = disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"Only {free} free bytes before {label}")
    cap = min(60, STOP-awake()-5)
    if cap <= 0:
        raise TimeoutError(f"No remaining delivery budget before {label}")
    mark, cpu = awake(), cpu_children()
    run = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         timeout=cap, text=True)
    with (WORK / "PUBLISH.jsonl").open("a") as stream:
        stream.write(json.dumps(dict(command=label, status=run.returncode, disk_free=free,
                                     awake_seconds=awake()-mark, cpu_seconds=cpu_children()-cpu,
                                     own_child_reaped=True, utc=utc())) + "\n")
    print(run.stdout, end="", flush=True)
    if run.returncode and not allow_error:
        raise RuntimeError(f"{label} exited {run.returncode}")
    return run


def commit(mode):
    paths = sorted((ROOT/"scripts").glob("sr1652_*.py")) + [OUT]
    if mode == "final":
        paths += [ROOT/"notes/SINGLETON770_20261123.md", ROOT/"notes/pending/step1652_IDEAS_ROWS.md"]
    prefix = str(OUT.relative_to(ROOT)) + "/"
    owned = {str(path.relative_to(ROOT)) for path in paths}

    def check_staged():
        current = git_run("list staged paths", ["git", "diff", "--cached", "--name-only"]).stdout
        assert all(path in owned or path.startswith(prefix) for path in current.splitlines()), current

    check_staged()
    git_run("stage step 1652", ["git", "add", "--", *map(str, paths)])
    check_staged()
    git_run("check staged artifact budget", [sys.executable, "-B", "scripts/check_artifact_budget.py"])
    git_run("check staged whitespace", ["git", "diff", "--cached", "--check"])
    message = {
        "freeze": "Freeze the singleton reading rule before the 770-letter trial",
        "source": "Record catalog header handling for the pinned 770-letter editions",
        "final": "Record step 1652 singleton reading practice results",
    }[mode]
    git_run("commit step 1652", ["git", "commit", "-m", message])


def push():
    for attempt in range(8):
        result = git_run("push origin main", ["git", "push", "origin", "main"], allow_error=True)
        if not result.returncode:
            return
        if "[rejected]" not in result.stdout and "non-fast-forward" not in result.stdout:
            raise RuntimeError("Push failed: " + result.stdout)
        git_run("pull and rebase own commits", ["git", "pull", "--rebase", "origin", "main"])
    raise RuntimeError("Origin main advanced during each of eight push attempts")


if __name__ == "__main__":
    command, = sys.argv[1:]
    if command == "receipts":
        with stage("Closeout resource checkpoint and retained packet pins"):
            receipts()
    elif command in {"freeze", "source", "final"}:
        commit(command)
    elif command == "push":
        push()
    else:
        raise ValueError(command)
