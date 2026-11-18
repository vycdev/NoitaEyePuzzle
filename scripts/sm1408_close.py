"""Verify preservation and seal compact metadata for SATMOVE83 artifacts."""
from collections import Counter
import json
from pathlib import Path

from sm1408_io import OUT, WORK, pin, read, verify, write
from sm1408_ladder import verify_freeze
from sm1408_run import HARD, awake, checkpoint


def close():
    assert awake() - read(OUT / "START.json")["awake_clock"] < HARD
    history = read(OUT / "PINS.json")["files"]
    for item in history:
        verify(item)
    for receipt in sorted(OUT.glob("RUN_*.json")):
        record = read(receipt)
        if "sealed" in record:
            for item in read(verify(record["sealed"])["path"]):
                verify(item)
    verify_freeze()
    events = [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
    lifecycle = [event for event in events if event["event"] in ("launch", "reaped")]
    starts, reaps = lifecycle[::2], lifecycle[1::2]
    for launch, reap in zip(starts, reaps, strict=True):
        assert launch["event"] == "launch" and reap["event"] == "reaped"
        assert launch["tag"] == reap["tag"]
    bulk = [WORK / "root_export", WORK / "root_export.cpp"]
    bulk.extend(path for path in sorted((WORK / "runs").rglob("*")) if path.is_file())
    write(OUT / "BULK_MANIFEST.json", dict(files=list(map(pin, bulk))))
    checkpoint("CLOSE", status="PASS", preserved_prior_pins=len(history), timed_children=len(reaps),
               watchdogs=Counter(x["watchdog"] for x in reaps if x["watchdog"]),
               child_error_exits=sum(x["returncode"] not in (0, None) for x in reaps),
               min_launch_free_bytes=min(x["disk_free_bytes"] for x in starts),
               peak_child_rss_bytes=max(x["peak_rss_bytes"] for x in reaps),
               workers=1, eye_access=False, gate_credit=0)


if __name__ == "__main__":
    close()
