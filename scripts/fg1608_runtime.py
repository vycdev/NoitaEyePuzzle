"""Task paths and awake deadlines for the unchanged W4 practice workers."""
from datetime import datetime, timezone
import os

import fg1605_runtime as previous
import lg1603_runtime as watchdog
from fm1577_common import ROOT, awake, read, utc, write
from gp1581_runtime import pin

WORK = ROOT / "generated/fg1608"
OUT = ROOT / "results/freshgate770_1608_20261122"
OLD = ROOT / "results/freshgate960_1605_20261122"
START_UTC = datetime.fromisoformat("2026-11-22T12:31:36+00:00")
LIMIT = previous.LIMIT
RESERVE = previous.RESERVE
RUNG_640_LIMIT = 3 * 3600 + 20 * 60
RUNG_640_TRIGGER = 80 * 60
ORDER = previous.ORDER
SEED_TEXT = "Noita W4 floor-reader sealed practice | FRESHGATE770 | 1608 | 2026-11-22"
CUTS = {770: (74, 76, 88, 76, 102, 92, 88, 89, 85),
        640: (61, 64, 73, 63, 85, 77, 73, 74, 70)}
cell = previous.cell
committed = previous.committed
install_signal_handlers = previous.install_signal_handlers


def setup(rung=None):
    os.umask(0o077)
    for name in ("tmp", "cache", "logs", "outputs", "outcomes"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    watchdog.WORK, watchdog.OUT, watchdog.LIMIT = WORK, OUT, LIMIT
    watchdog.RESERVE = LIMIT - RUNG_640_LIMIT if rung == 640 else RESERVE
    os.environ.update(watchdog.environment())
    if not (OUT / "START.json").exists():
        now = awake()
        elapsed = (datetime.now(timezone.utc) - START_UTC).total_seconds()
        write(OUT / "START.json", dict(utc=START_UTC.isoformat(), sampled_utc=utc(),
                                       start_awake=now-elapsed, hard_awake_seconds=LIMIT,
                                       start_disk_free_bytes=133200000*1024,
                                       resources_at_awake_anchor=watchdog.resources()))


def deadline(rung=None):
    start = read(OUT / "START.json")["start_awake"]
    return start + (RUNG_640_LIMIT if rung == 640 else LIMIT - RESERVE)


def begin(stage, rung=None):
    assert awake() < deadline(), "Measured-awake stage deadline reached"
    checkpoint(f"{stage}_START", status="RUNNING", resources=watchdog.resources(),
               deadline_awake=deadline(rung))


def checkpoint(name, **kwargs):
    return watchdog.checkpoint(name, **kwargs)


def require_freeze():
    for name in ("PLAN.md", "PINS.json", "STAGE0.json"):
        committed(OUT / name)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    for spec in read(OUT / "PINS.json")["files"]:
        watchdog.assert_pin(ROOT / spec["path"], spec)
