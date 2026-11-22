"""Verify step 1584's open practice inputs without launching a search."""
from datetime import datetime, timezone
import sys

from fm1577_common import awake, read, utc, write
from gp1581_runtime import pin
from ws1584_job import verify
from ws1584_plants import paths
from ws1584_scale import grade
from wt1586_runtime import GIB, HARD_LIMIT, OUT, ROOT, checkpoint, resources, setup

PRIOR = ROOT / "results/w4scale2_1584_20261122"
JOB_CARDS = (33, 37)
PAST = ROOT / "generated/ws1584"
OPEN_INPUT = ROOT / "generated/gp1581/runs/W4-29-ENdev-floor.input.json"
OPEN_KEY = PAST / "runs/W4-29-EN-keyed.json"
OPEN_CERT = PAST / "open-en-replay.json"


def checked(path, record):
    assert pin(path) == record, path
    return read(path)


def verify_inputs():
    job = verify()
    generation = read(PRIOR / "STAGE1.json")["plants"]
    families = {}
    for n in JOB_CARDS:
        for lang in ("EN", "FI"):
            tag = f"W4-{n}-{lang}"
            case = next(row for row in job["cases"] if row["id"] == tag)
            records = {row["path"]: row for row in generation[tag]["files"]}
            found = {}
            for role, path in zip(("plant", "key", "shuffle"), paths(n, lang), strict=True):
                record = pin(path)
                assert record == records[record["path"]], record
                assert record["sha256"] == case["inputs"][role]["sha256"], record
                assert record["bytes"] == case["inputs"][role]["bytes"], record
                found[role] = record
            families[tag] = found
    return dict(job_pairs=len(job["cases"]), inputs=families)


def replay_open():
    original = read(PRIOR / "STAGE0.json")
    keyed = read(PRIOR / "RUN_W4-29-EN-keyed.json")
    packet = checked(OPEN_INPUT, original["open_input"])
    assert keyed["input"] == original["open_input"]
    answer = checked(OPEN_KEY, keyed["output"])["certificate"]
    certificate = checked(OPEN_CERT, original["worker_replay"]["output"])["certificate"]
    grading = grade(packet, answer, certificate)
    assert grading.pop("passed")
    assert grading == original["new_certificate"], grading
    return dict(input=pin(OPEN_INPUT), keyed_snapshot=pin(OPEN_KEY), snapshot=pin(OPEN_CERT),
                grade=grading, searches_launched=0)


def main(start_utc, start_disk_kib, page_size, free, inactive):
    OUT.mkdir(parents=True, exist_ok=True)
    setup()
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(start_utc)).total_seconds()
    start = awake() - age
    write(OUT / "START.json", dict(start_utc=start_utc, start_awake=start, hard_awake_seconds=HARD_LIMIT,
                                  initial_disk_free_bytes=int(start_disk_kib) * 1024,
                                  initial_free_plus_inactive_bytes=int(page_size) * (int(free) + int(inactive)),
                                  clock="CLOCK_UPTIME_RAW; mapped from start UTC on no-sleep Mac"))
    stats = resources()
    checkpoint("STAGE0_START", start, status="RUNNING", resources=stats, stage_cap_seconds=900)
    fields = {}
    try:
        assert stats["disk_free_bytes"] >= 6 * GIB, "Free disk below 6 GiB"
        fields.update(verify_inputs())
        fields["replay29"] = replay_open()
        assert awake() - start < 900, "Stage 0 awake cap"
    except (AssertionError, KeyError, OSError, RuntimeError, ValueError) as error:
        checkpoint("STAGE0", start, status="STAGE0-FAIL", error=f"{type(error).__name__}: {error}", **fields)
        return 1
    checkpoint("STAGE0", start, status="PASS", **fields)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
