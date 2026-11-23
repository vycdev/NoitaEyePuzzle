"""Verify and copy only opened practice artifacts, then replay the stock closures."""

from shutil import copyfile
import os

import pysolvers

from ft1578_runtime import Child, awake, pin, read, verify
from hr1677_common import (ARCHIVE, FREEZE, LANE1, OUT, PILOT, TIMER, WORK, archive_pin,
                           checkpoint, paths)
from nj1606_common import setup


def locate():
    setup(WORK / "tmp")
    stage = read(OUT / "STAGE0_START.json")
    end = stage["deadline_awake"]
    assert awake() < end
    manifest = read(ARCHIVE / "PACKETS.json")
    protocol = ARCHIVE / "PROTOCOL.json"
    verify(manifest["protocol"], protocol)
    verify(read(protocol)["prior_freeze"], FREEZE)
    stock = read(FREEZE)
    for spec in [*stock["scripts"], stock["historical_decoder"]]:
        verify(spec)
    verify(stock["native_sat"], pysolvers.__file__)
    checks = []
    for tag in (PILOT, "fi0-960"):
        for part, target in zip(("packet", "root", "answer"), paths(tag), strict=True):
            spec = archive_pin(manifest, tag, part)
            copyfile(spec["path"], target)
            if part == "answer":
                target.chmod(0o600)
            checks.append(verify(spec, target))
            if part in ("packet", "root") and tag == PILOT:
                verify(spec, WORK.with_name("prefixclass37_1675") / "inputs" / target.name)
    timer = LANE1 / "generated/sealed37_1668/solver" / TIMER.name
    copyfile(timer, TIMER)
    verify(stock["native_timer"], TIMER)
    decision = read(ARCHIVE / "STAGE1_DECISIONS.json")["decisions"][PILOT]
    original = WORK / "solver/1668-pilot.snapshot.json"
    copyfile(LANE1 / decision["search_seal"]["path"], original)
    verify(decision["search_seal"], original)
    live = WORK / "solver/1674-pilot.snapshot.json"
    copyfile(LANE1 / "generated/suffixnogood37_1674/solver" / f"{PILOT}.snapshot.json", live)
    assert read(live)["cnf"] == read(original)["cnf"]
    checkpoint("STAGE0_PINS", status="VERIFIED", inputs=checks, timer=pin(TIMER),
               freeze=pin(FREEZE), practice_protocol=pin(protocol), historical_1668=pin(original),
               historical_1674=pin(live))
    out = WORK / "solver/baseline.snapshot.json"
    cap = end - awake() - 0.3
    child = Child("hr1677_baseline.py", lambda start: (
        *paths(PILOT), original, out, start, cap, os.getpid()),
        WORK / "solver/baseline.log", cap)
    timing = child.wait()
    if not out.exists():
        checkpoint("STAGE0", status="ERROR", timing=timing, log=pin(WORK / "solver/baseline.log"))
        return
    row = read(out)
    checkpoint("STAGE0", status=row["status"], timing=timing, snapshot=pin(out),
               stock_cnf=row["cnf"], formula_sha256=row["formula_sha256"],
               initial_root_closed=row["initial_root_closed"], root_closed=row["root_closed"],
               open_sizes=row.get("open_sizes", []), supplied_reads=row["supplied_reads"],
               conflicts=row["sat"]["conflicts"], history=row["history"])


if __name__ == "__main__":
    locate()
