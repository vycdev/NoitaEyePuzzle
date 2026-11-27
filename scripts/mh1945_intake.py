"""Verify the retained synthetic inputs and replay the frozen T4 handoff."""

from functools import partial
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import process_time
from unittest.mock import patch

import ff1926_intake as frontier
import ff1926_run as reader
import pf1937_release as prefix
from cd1917_intake import audit, matched
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from jm1896_solver import Capped, filtered

RECORD = ROOT / "results/multihand_1945_20261127"
OUT = RECORD
if os.environ.get("MH1945_REPLAY_DIR"):
    OUT = (ROOT / os.environ["MH1945_REPLAY_DIR"]).resolve()
    assert OUT.is_relative_to(RECORD / "generated") and OUT != RECORD / "generated"
WORK = OUT / "generated"
ARCHIVE = ROOT / "results/prefixfresh_1937_20261127"
LANE = ROOT.parent / "NoitaEyePuzzle-lane3"
PREVIOUS = LANE / "results/prefixrel_1936_20261127/generated/inputs"
ASSETS = WORK / "assets"
VERSION = "mh1945-pilot"
PILOT = {"T1": 32, "T3": 32, "T4": 64, "D4": 32}
CAP = {0: 1500, 1: 2400, 2: 4200, 3: 600, 4: 14400}


def initialize():
    environment(folder("tmp"))
    if not (OUT / "START.json").exists():
        write(OUT / "START.json", dict(utc=utc(), awake_origin=awake(), hard_awake_seconds=14400,
                                      step=1945, max_workers=2, clock="CLOCK_UPTIME_RAW"))


def checkpoint(label, status, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["awake_origin"], 3), status=status, **fields)
    write(OUT / f"{label}.json", row)
    print(label, status, row["awake_seconds"], flush=True)
    return row


def begin(stage):
    free = free_disk()
    start = read(OUT / "START.json")["awake_origin"]
    label = f"STAGE{stage}_START"
    prior = read(OUT / f"{label}.json")
    end = prior["awake_deadline"] if prior else min(
        start + 14400 - 180, (start if stage == 0 else awake()) + CAP[stage])
    if awake() >= end:
        raise Capped(f"Stage {stage} awake limit")
    if prior is None:
        checkpoint(label, "RUNNING", awake_deadline=end, free_bytes=free, cap_awake_seconds=CAP[stage])
    return end


def folder(label):
    location = WORK / label
    location.mkdir(parents=True, exist_ok=True)
    return location


def copy_checked(spec, source=None, destination=None):
    source = LANE / spec["path"] if source is None else source
    destination = folder("inputs") / source.name if destination is None else destination
    verify(spec, source)
    shutil.copy2(source, destination)
    return verify(spec, destination)


def frozen_record(revision, file):
    path = ROOT / file
    content = subprocess.check_output(["git", "show", f"{revision}:{file}"])
    assert path.read_bytes() == content, f"Frozen receipt changed: {file}"
    return read(path)


def inputs(tag):
    plant = tag.removesuffix("-shuffle")
    return (read(WORK / f"inputs/{tag}.packet.json"),
            read(WORK / f"inputs/jm1896_{plant}.menu-A.json"))


def scope():
    return patch.multiple(reader, ENGINE=ASSETS / "fr1930_frontier", folder=folder,
                          finish=partial(frontier.finish, engine=ASSETS / "cd1917_search"))


def deadline_guard(end):
    if awake() >= end:
        raise Capped("Stage awake limit")


def read_first(packet, depth, end):
    clipped = prefix.clipped(packet[0], depth)
    domains = filtered(clipped, packet[1])
    for x, row in [(0, list(range(clipped["n"]))), *clipped["moves"]]:
        assert row in domains[x], x
        domains[x] = [row]
    with prefix.exact_prefix(clipped, domains, set(), partial(deadline_guard, end)) as (key, _, stats):
        assert key is not None, stats
    return clipped, domains, key, stats


def intake(end):
    from pysat import __version__

    first_cpu = process_time()
    pf = frozen_record("a01619b13", "results/prefixfresh_1937_20261127/RELEASE_FREEZE.json")
    ff = frozen_record("7bd0ba818", "results/frontiers_1930_20261127/FREEZE.json")
    assert pf["version"] == "pr1937-v1" and ff["version"] == "ff1930-v2" and pf["pysat"] == __version__
    assert pf["settings"]["depths"] == list(prefix.DEPTHS)
    live_sources = {p["path"]: verify(p) for p in (*pf["code"], *ff["code"], *pf["downstream"])}
    route = copy_checked(pf["binary"], destination=folder("assets") / "pr1937-v1")
    binaries = {"route": route}
    for name in ("native", "inherited_binary"):
        spec = pf["frozen_downstream_binaries"][name]
        assert all(ff[name][key] == spec[key] for key in ("bytes", "sha256"))
        binaries[name] = copy_checked(spec, LANE / spec["path"], ASSETS / Path(spec["path"]).name)
    draws = read(ARCHIVE / "DRAWS.json")
    verify(read(ARCHIVE / "RETENTION.json")["draws"], ARCHIVE / "DRAWS.json")
    cases = {}
    for tag, spec in draws["packets"].items():
        deadline_guard(end)
        plant = tag.removesuffix("-shuffle")
        choices = read(ARCHIVE / f"MENU_{plant}.json")["choices"]["arms"]["A"]["input"]
        menu_target = WORK / "inputs" / Path(choices["path"]).name
        menu = verify(choices, menu_target) if menu_target.exists() else copy_checked(choices)
        cases[tag] = {field: copy_checked(spec[field]) for field in ("packet", "mask")} | {"menu": menu}
        if tag != plant:
            cases[tag]["shuffle_changed"] = matched(inputs(plant)[0], inputs(tag)[0])
    checks = read(ROOT / "results/resetfirst_1913_20261127/rf1913_STAGE0.json")["inputs"]["FA-480"]
    fa_packet = copy_checked(checks["packet"], PREVIOUS / Path(checks["packet"]["path"]).name)
    fa_answer = LANE / checks["truth"]["path"]
    if not fa_answer.is_file():
        fa_answer = PREVIOUS / Path(checks["truth"]["path"]).name
    verify(checks["truth"], fa_answer)
    replay = audit(read(ROOT / fa_packet["path"]), read(fa_answer))
    assert replay["messages"] == 9 and replay["letters"] == 1027
    checkpoint("STAGE0_PINS", "PASS", sources=list(live_sources.values()), binaries=binaries, cases=cases,
               fa={"packet": fa_packet, "key": checks["truth"], "replay": replay})
    frozen = read(ARCHIVE / "HELD_HANDOFF.json")["audit"]["T4"]
    replay_cpu = process_time()
    packet = inputs("T4")
    clipped, domains, key, stats = read_first(packet, 64, end)
    prefix_cpu = process_time() - replay_cpu
    core = reader.backbone(clipped, domains, key, 300, end)
    assert core["status"] == "COMPLETE"
    with scope():
        policy = reader.modes(packet[0], {x: key["T"][x] for x in core["rows"]})
        profile, _ = reader.native("profile", packet[0], key["q"], policy, "T4_regression", 180, end)
    verify(frozen["wire"], ROOT / profile["wire"]["path"])
    assert profile["status"] == frozen["frontier_profile"] == "START_CONFLICT"
    checkpoint("T4_REGRESSION_SEALED", "SEALED", wire=profile["wire"], status_at_frontier=profile["status"],
               fixed_rows=core["rows"], prefix_tries=stats["tries"],
               solver_cpu_seconds=prefix_cpu + core["cpu_seconds"] + profile["cpu_seconds"])
    subprocess.run([sys.executable, "-B", ROOT / "scripts/mh1945_grade.py", "regression"], check=True,
                   timeout=max(1, end - awake()))
    checkpoint("STAGE0", "PASS", authenticated_inputs=len(cases), fa_messages=9,
               t4=pin(OUT / "T4_REGRESSION.json"),
               controller_cpu_seconds=round(process_time() - first_cpu, 6))


if __name__ == "__main__":
    initialize()
    try:
        intake(begin(0))
    except Exception as error:
        checkpoint("STAGE0", "STOP", reason=f"{type(error).__name__}: {error}")
        raise
