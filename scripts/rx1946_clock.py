"""Stage and resource receipts for rx1946-v1."""

from resource import getrusage, RUSAGE_CHILDREN, RUSAGE_SELF
from shutil import disk_usage

from ft1578_runtime import awake, read, utc, write
from rx1946_panels import OUT, ROOT


def elapsed():
    return awake() - read(OUT / "START.json")["awake_origin"]


def cpu_seconds():
    uses = [getrusage(kind) for kind in (RUSAGE_SELF, RUSAGE_CHILDREN)]
    return sum(use.ru_utime + use.ru_stime for use in uses)


def checkpoint(name, **payload):
    row = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
               inclusive_cpu_seconds=round(cpu_seconds(), 3), **payload)
    write(OUT / f"{name}.json", row)
    print(f"{name} {row.get('status', '')} {row['awake_seconds']:.3f} awake seconds",
          flush=True)
    return row


def begin(index, cap):
    now = elapsed()
    end = min(10800, cap if index == 0 else now + cap)
    free = disk_usage(ROOT).free
    if free < 6 * 2**30:
        raise OSError(f"Only {free} bytes free, below 6 GiB")
    tick(end)
    checkpoint(f"STAGE{index}_START", free_bytes=free, deadline_awake_seconds=end)
    return end


def tick(end):
    now = elapsed()
    if not 0 <= now < end:
        raise TimeoutError(f"Awake-time limit at {now:.3f}s (deadline {end:.3f}s)")
    return now
