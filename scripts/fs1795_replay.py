"""Replay the step 1789 bank fitter through its frozen, guarded entry points."""
from datetime import datetime, timezone
import shutil
import sys
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/freesite_1795"
OUT = ROOT / "results/freesite_1795_20261125"
PRIOR = ROOT / "results/jointsites_1789_20261125"
RULE = OUT / "fs1795_rule.json"
WALL_START = "2026-11-25T21:54:10+00:00"


def setup():
    for item in ("assets", "inputs", "sources", "workers", "tmp"):
        (WORK / item).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    environment(WORK / "tmp")
    return free_disk()


def start():
    free = setup()
    path = OUT / "fs1795_start.json"
    if path.exists():
        return read(path)
    origin = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(WALL_START)).total_seconds()
    data = dict(start_utc=WALL_START, start_awake=awake() - elapsed, hard_awake_seconds=14400,
                free_bytes=free, origin=origin, upstream=origin, workers=1,
                disk_floor_bytes=6 << 30, footprint_bytes=5 << 30, rule=pin(RULE))
    write(path, data)
    return data


def checkpoint(name, **fields):
    begin = start()["start_awake"]
    elapsed = awake() - begin
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(14400 - elapsed, 3), **fields)
    write(OUT / f"fs1795_{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def configure():
    import ho1783_run as h
    import js1789_replay as historical
    import js1789_run as fit

    setup()
    h.WORK, h.OUT, h.ASSETS = WORK, OUT, WORK / "assets"
    h.setup()
    h.clock = start
    h.adapter.read = lambda path: start() if path == OUT / "START.json" else read(path)
    h.ACTIVE = start()["start_awake"] + 14400 - 180
    h.require_time()
    h.adapter.WORKER = ROOT / "scripts/fs1795_worker.py"
    historical.WORK = fit.WORK = WORK
    fit.LIB = WORK / "assets/js1789.dylib"
    return h, fit


def replay():
    import js1789_replay as old
    import jr1787_stage0 as repair
    import sp1788_replay as site

    h, fit = configure()
    checkpoint("replay_start", status="RUNNING")
    specs = read(site.OUT / "REPLAYS.json")["source_pins"]
    archive = read(repair.ARCHIVE / "PROTOCOL.json")["public_sources"]["en0"]
    for spec in [*specs.values(), archive]:
        filename = f"pg{spec['id']}.txt"
        target = WORK / "sources" / filename
        if target.exists():
            verify(spec["raw"], target)
            continue
        for lane in range(1, 16):
            clone = ROOT.with_name("NoitaEyePuzzle" + (f"-lane{lane}" if lane > 1 else ""))
            paths = [clone / spec["raw"]["path"], *(clone / "generated" / sub / "sources" / filename
                     for sub in ("jointsites_1789", "sitepath_1788", "jointrepair_1787", "handoff_1783",
                                 "layoutread_1776", "jointlayout_1778"))]
            for path in paths:
                if path.is_file():
                    try:
                        verify(spec["raw"], path)
                    except ValueError:
                        continue
                    shutil.copyfile(path, target)
                    break
            if target.exists():
                break

    # The historical script writes its stage receipt through h.checkpoint.
    # Its read-only receipt lookup remains in the historical result directory.
    with patch.object(old, "setup", lambda: None), patch.object(old, "stage", lambda _: h.require_time()), \
         patch.object(h, "checkpoint", lambda _, **fields: checkpoint("replay_packets", **fields)):
        old.stage0()
    build = fit.compile_native()
    rule_path = WORK / "inputs/fitter-rule.json"
    write(rule_path, fit.RULE)
    ledger = read(OUT / "fs1795_bank_lists.json") or {"cases": {}}
    cases = ledger["cases"]
    development = read(PRIOR / "DEVELOPMENT.json")["cases"]
    nulls = read(PRIOR / "DEVELOPMENT_SHUFFLES.json")["cases"]
    for tag in (*fit.archived_cases(), "shuffle-en"):
        h.require_time()
        if tag in cases:
            verify(cases[tag]["output"])
            continue
        packet = fit.packet_for(tag)
        result = fit.caps(tag, fit.prefix(packet, h.CUTS), rule_path, independent=tag in nulls)
        historical = (development | nulls)[tag]["bank_list"]["output"]
        if result["output"] is None:
            raise TimeoutError(f"{tag} frozen bank fitting returned {result['timing']['status']}")
        verify(historical, ROOT / result["output"]["path"])
        cases[tag] = result
        checkpoint("bank_lists", status="COMPLETE" if len(cases) == 16 else "RUNNING",
                   cases=cases, build=build, verified_historical_hashes=len(cases))


def additional_lists():
    """Replay the remaining standard 1789 lists after the active study gate."""
    h, fit = configure()
    checkpoint("additional_lists_start", status="RUNNING")
    previous = read(PRIOR / "HOLDOUT_SEALS.json")
    draws, hidden = fit.prep_holdouts()
    assert set(draws) == set(previous["draws"])
    for tag, draw in draws.items():
        assert all(draw["answer"][k] == previous["draws"][tag]["answer"][k]
                   for k in ("sha256", "bytes"))
    cases = {"shuffle-fi": fit.prefix(fit.packet_for("shuffle-fi"), h.CUTS)} | hidden
    rule_path = WORK / "inputs/fitter-rule.json"
    write(rule_path, read(PRIOR / "POWER_FREEZE.json")["selected"])
    published_lists = {
        "shuffle-fi": read(PRIOR / "DEVELOPMENT_SHUFFLES.json")["cases"]["shuffle-fi"]["bank_list"]
    } | previous["lists"]
    saved = read(OUT / "fs1795_additional_lists.json")
    reports = saved["cases"] if saved else {}
    for tag, supplied in cases.items():
        h.require_time()
        if tag in reports:
            verify(reports[tag]["output"])
            continue
        result = fit.caps(tag, supplied, rule_path, independent="shuffle" in tag)
        expected = published_lists[tag]["output"]
        if result["output"] is None:
            raise TimeoutError(f"{tag} archived fit ended {result['timing']['status']}")
        verify(expected, ROOT / result["output"]["path"])
        reports[tag] = result
        checkpoint("additional_lists", status="COMPLETE" if len(reports) == len(cases) else "RUNNING",
                   cases=reports, verified_historical_hashes=len(reports))


if __name__ == "__main__":
    if sys.argv[1:] == ["additional"]:
        additional_lists()
    else:
        replay()
