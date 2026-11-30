"""Shared clock, pinned range worker routing, and receipts for step 2129."""

from contextlib import contextmanager
from time import process_time
from unittest.mock import patch

import eb2125_pool as base_pool
import eb2125_protocol as base_protocol
from rc2124_protocol import LANE1, ROOT, awake, check, pin, read, utc, verified, write

OUT = ROOT / "results/corpustree_2129_20261130"
WORK = OUT / "generated"
CAP = 30
WORKERS = 2
ORDER_SEED = "ctr2129/20261130/order/v1"
BRIDGE_SEED = "ctr2129/20261130/bridge/v1"
PLANT_SEED = "ctr2129/20261130/plants/v1"
DECOY_SEED = "ctr2129/20261130/decoys/v1"
PATTERN_CAP = 3_000_000
FIRST_SAMPLE = 2_000
MAX_FIRST_SURVIVORS = 20
CHUNK = 5_000
REFUTED, CAPPED, CONSISTENT = base_protocol.OUTCOMES
RANGES = {"base": ((8, 16),), "V1": ((4, 7), (17, 24))}
PLANT_PLAN = (
    ("EN1", "EN", 8, "base"), ("EN2", "EN", 12, "base"),
    ("OTHER1", "other", 16, "base"), ("EN1", "EN", 5, "V1"),
    ("OTHER2", "other", 20, "V1"),
)


def environment():
    with patch.object(base_protocol, "WORK", WORK):
        base_protocol.environment()


def deadline():
    start = read(OUT / "START.json")
    return start["start_clock_ns"] / 1e9 + start["hard_limit_awake_s"] - 180


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_clock_ns"] / 1e9
    receipt = dict(utc=utc(), awake_s=round(elapsed, 3),
                   remaining_awake_s=round(start["hard_limit_awake_s"] - elapsed, 3), **fields)
    write(OUT / f"{name}.json", receipt)
    print(name, receipt.get("status"), receipt["awake_s"], flush=True)
    return receipt


def begin(stage):
    stop = deadline()
    check(stop)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=stop)
    return stop


def packet(glyphs, crib, variant=None):
    case = dict(n=83, reader_count=27, ciphertext=glyphs, pattern=crib)
    return (dict(case, width=[8, 16]) if variant is None else dict(case, variant=variant))


def packed_packet(glyphs, crib, variant):
    return packet(glyphs, crib.hex(), variant)


class FastRangeProcess(base_pool.RangeProcess):
    """Send a sheet once per subprocess and pack the 270 crib tokens."""

    def __init__(self, archive, stage, serial):
        self.last_sheet = None
        super().__init__(archive, stage, serial)

    def send(self, job):
        info, case = job
        glyphs = case["ciphertext"]
        if self.last_sheet is glyphs:
            return super().send((info, dict(case, ciphertext=None)))
        self.last_sheet = glyphs
        return super().send(job)


class WarmPool(base_pool.RangePool):
    def __init__(self, archive, label, program):
        super().__init__(archive, label)
        self.program = program

    def start_workers(self, count):
        original = base_pool.subprocess.Popen

        def start(command, **kwargs):
            index = command.index(str(ROOT / "scripts/eb2125_worker.py"))
            command[index] = str(ROOT / "scripts" / self.program)
            return original(command, **kwargs)

        with patch.object(base_pool.subprocess, "Popen", start):
            super().start_workers(count)


@contextmanager
def worker_pool(archive, label, variant=True, bridge=False, accelerate=False):
    program = "bv2128_worker.py" if variant else "eb2125_worker.py"
    if bridge:
        program = "ctr2129_bridge_worker.py"
    if accelerate:
        program = "ctr2129_fast_worker.py"
    process_type = FastRangeProcess if accelerate else base_pool.RangeProcess
    with patch.multiple(base_pool, WORK=WORK, WORKERS=WORKERS, RangeProcess=process_type):
        workers = WarmPool(archive, label, program)
        try:
            yield workers
        finally:
            workers.close()


def run_all(workers, jobs, stop):
    results = list(workers.run(jobs, stop))
    check(stop)
    assert len(results) == len(jobs)
    return results


def measure():
    """The controller's CPU accounting excludes guarded subprocesses."""
    return process_time()
