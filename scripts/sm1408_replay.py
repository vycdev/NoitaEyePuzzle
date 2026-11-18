"""Re-run the frozen SATMOVE83 checks and oracle ladder in a new local directory."""
from pathlib import Path
import re
import sys

import sm1408_close as close
import sm1408_count as count
import sm1408_io as io
import sm1408_ladder as ladder
import sm1408_run as run


def replay(tag):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", tag):
        raise ValueError("use an alphanumeric replay tag")
    work = io.WORK / "replays" / tag
    if work.exists():
        raise FileExistsError(work)
    for module in (io, run, ladder, close, count):
        module.WORK = work
        module.OUT = work / "receipts"
    ladder.NATIVE = work / "root_export"
    ladder.DERIVED = work / "root_export.cpp"
    run.FIRST = run.utc()
    run.setup()
    run.stage0()
    ladder.stage1()
    ladder.stage2()
    ladder.stage3()
    ladder.stage4()
    if io.read(io.OUT / "RUN_pilot_en9_A.json")["status"] == "WATCHDOG_MEMORY":
        count.measure()
    close.close()


if __name__ == "__main__":
    replay(sys.argv[1])
