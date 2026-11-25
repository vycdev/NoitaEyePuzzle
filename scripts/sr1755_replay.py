"""Regenerate the short-return checks in ignored storage without replacing receipts."""
from pathlib import Path
from tempfile import mkdtemp

import sr1755_run as job

if __name__ == "__main__":
    job.WORK.mkdir(parents=True, exist_ok=True)
    job.WORK = Path(mkdtemp(prefix="replay-", dir=job.WORK))
    job.OUT = job.WORK / "receipts"
    job.OUT.mkdir()
    job.r.environment(job.WORK / "tmp")
    job.r.write(job.OUT / "START.json",
                dict(start_utc=job.r.utc(), start_awake=job.r.awake(),
                     hard_awake_seconds=job.HARD_LIMIT, free_bytes=job.r.free_disk()))
    job.regression()
    job.pilot()
