"""Run the opened 57-card copy-window practice ladder."""

from datetime import datetime
from pathlib import Path
from shutil import disk_usage
from time import process_time

from jp1746_checks import geometry
from jp1746_heldout import grade_opened, pair
from jp1746_solver import awake, digest, read, solve_case, sync_write, utc


WORK = Path("generated/copyladder_1751")
REPORT = Path("results/copyladder_1751_20261125")
PRIOR = Path("results/jointpair_1746_20261124")
PRIOR_WORK = Path("generated/jointpair_1746")
STARTED = "2026-11-24T23:53:21+00:00"
GIB = 2**30


def checkpoint(name, **fields):
    start = read(REPORT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["awake_start"], 3), **fields)
    sync_write(REPORT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def deadline():
    start = read(REPORT / "START.json")
    end = start["awake_deadline"] - 120
    if awake() >= end:
        raise TimeoutError("Four-hour awake cap minus closeout reserve")
    if disk_usage(".").free < 6 * GIB:
        raise OSError("Less than 6 GiB available")
    return end


def pin(path):
    return dict(bytes=path.stat().st_size, sha256=digest(path))


def protected():
    intake = read(PRIOR / "SEALED_INPUTS.json")
    closed = [spec for pair in intake["inputs"].values() for spec in (pair["packet"], pair["root"])]
    closed += list(intake["commitments"].values())
    # For unopened files use the published digest and compare metadata without reading bytes.
    unopened = {}
    for spec in closed:
        path = Path(spec["path"])
        if path.as_posix() in unopened:
            continue
        locked = path.parent.name == "evaluator"
        current = (path.parent if locked else path).stat()
        if locked:
            assert current.st_mode & 0o777 == 0
        else:
            assert current.st_size == spec["bytes"]
        unopened[path.as_posix()] = dict(
            published_sha256=spec["sha256"], published_bytes=spec["bytes"],
            metadata="locked parent" if locked else "file", inode=current.st_ino,
            mode=oct(current.st_mode & 0o7777), modified_ns=current.st_mtime_ns,
            changed_ns=current.st_ctime_ns,
        )
    paths = [Path("results/longjob/generated/REQUEST.json"), *Path("scripts").glob("jp1746_*")]
    paths += [PRIOR / name for name in ("SEALED_INPUTS.json", "SEALED_PROTOCOL.json", "SEALED_BUNDLE.json")]
    paths += [path for path in PRIOR_WORK.rglob("*") if "sealed" not in path.parts and path.is_file()]
    paths += [Path(spec["path"]) for spec in read(PRIOR / "SEALED_BUNDLE.json")["local_assets"]]
    paths += [path for path in Path("results/jointpair_1746/generated").rglob("*") if path.is_file()]
    return dict(hashed={str(path): pin(path) for path in sorted(set(paths))}, unopened=unopened)


def start():
    available = disk_usage(".").free
    assert available >= 6 * GIB, "Less than 6 GiB available"
    # The first recorded shell clock predates this Python process.
    elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(STARTED)).total_seconds()
    since = awake() - max(0, elapsed)
    sync_write(REPORT / "START.json", dict(utc=STARTED, awake_start=since,
                                          awake_deadline=since + 14400, disk_bytes=available))
    checkpoint("STAGE0_START", status="RUNNING", protected=protected())


def run_joint(label, packet, root, proposal, cpu, end):
    output = WORK / "joint" / label
    spec = dict(label=label, packet=str(packet), root=str(root),
                proposal=str(proposal) if proposal else None)
    state = solve_case(spec, output, geometry(), resume=(output / "PROGRESS.json").exists(),
                       cpu_budget=cpu, wall=end)
    witness = output / "witness_0.json"
    fields = ("status", "reason", "cpu_seconds", "awake_seconds", "surviving_branches",
              "initial_fixed_rows", "fixed_rows", "closed_mass", "completed_queries", "counters")
    summary = {name: state.get(name) for name in fields}
    if witness.exists():
        summary["witness_sha256"] = digest(witness)
    return summary, read(witness)["key"] if witness.exists() else None


def regression():
    end = deadline()
    label = "fi0"
    intake = read(PRIOR / "OPENED_INPUTS.json")
    packet, root = pair(intake, label)
    proposal = PRIOR_WORK / "v6/runs/opened-57-fi0-760.v6-proposal.json"
    answer = intake["commitments"][label]
    assert digest(answer["path"]) == answer["sha256"]
    case = "regression-fi0-760"
    result, key = run_joint(case, packet, root, proposal, 1800, end)
    result["grade"] = grade_opened(read(packet), read(answer["path"])["key"], key)
    original = read(PRIOR / "STAGE3A.json")["cases"][label]["joint"]
    status = "PASS" if result["grade"] == original["grade"] else "DIFFERENT"
    checkpoint("REGRESSION", status=status, result=result,
               original_cpu_seconds=original["cpu_seconds"], inputs={
                   str(item): pin(item) for item in (packet, root, proposal)
               })


if __name__ == "__main__":
    start()
    regression()
