"""Rebuild the pinned Separator practice solvers in step 2070 storage."""

import json
import shutil
import subprocess

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify
import sd2065_build as archived

OUT = ROOT / "results/scoutrepair_2070_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
BR_COMMIT = "00432cfdf"
SCOUT, SCORE, READER, CO, REPAIR = (
    BUILD / name for name in ("sd2065-scout", "em2064-v1.dylib", "em2064-reader", "co2012-v1", "br2061-v1")
)
MODELS = [BUILD / f"{lang}.lm" for lang in ("en", "fi")]


def checked_command(args, end, **kwargs):
    free_disk()
    return subprocess.run(args, check=True, timeout=min(120, end - awake()), **kwargs)


def committed(relative, end):
    return checked_command(
        ["git", "-C", str(LANE2), "show", f"{BR_COMMIT}:{relative}"], end,
        capture_output=True,
    ).stdout


def rebuild(end):
    BUILD.mkdir(parents=True, exist_ok=True)
    archived.BUILD, archived.SCOUT, archived.DLL = BUILD, SCOUT, SCORE
    archived.READER, archived.CO, archived.MODELS = READER, CO, MODELS
    local = archived.rebuild(end)
    sd_pin = next(row for row in read(archived.HERE / "FREEZE.json")["builds"]
                  if row["path"].endswith("/sd2065-scout"))
    verify(sd_pin, SCOUT)

    basin = "results/basinreach_2061_20261129"
    stage0 = json.loads(committed(f"{basin}/STAGE0.json", end))
    freeze = json.loads(committed(f"{basin}/FREEZE.json", end))
    source_pins = {row["path"]: row for row in freeze["sources"]}
    includes = ("br2061_entry.hpp", "br2061_escape.hpp")
    included = []
    for name in includes:
        relative = f"scripts/{name}"
        target = BUILD / name
        target.write_bytes(committed(relative, end))
        included.append(verify(source_pins[relative], target))
    for name in ("nd2059_descent.hpp", "pr2058_peel.hpp", "dh2050_replay.hpp",
                 "dh2050_search.hpp", "ew2057_probe.hpp", "ew2057_reader.hpp"):
        relative = f"scripts/{name}"
        target = ROOT / relative
        if relative in source_pins:
            included.append(verify(source_pins[relative]))
        else:
            assert target.read_bytes() == committed(relative, end)
            included.append(pin(target))

    score_header = "nd2059_fixed_scorer.hpp"
    br_original = LANE2 / basin / "generated/build"
    upstream = next(row for row in read(LANE2 / "results/nearrepair_2059_20261129/STAGE0.json")
                    ["builds"]["task_builds"] if row["path"].endswith(f"/{score_header}"))
    shutil.copyfile(br_original / score_header, BUILD / score_header)
    included.append(verify(upstream, BUILD / score_header))
    raw = br_original / "nd2059_reader.cpp"
    verify(next(row for row in read(LANE2 / "results/nearrepair_2059_20261129/STAGE0.json")
                ["builds"]["task_builds"] if row["path"].endswith("/nd2059_reader.cpp")), raw)
    source = raw.read_text()
    for old, new in (
        ('#include "nd2059_entry.hpp"', '#include "br2061_entry.hpp"'),
        ("nd_packet(packet, key, seed, start, budget, deadline, arm, limit);",
         "br_packet(packet, key, seed, start, budget, deadline, arm, limit);"),
    ):
        assert source.count(old) == 1
        source = source.replace(old, new)
    reader = BUILD / "br2061_reader.cpp"
    reader.write_text(source)
    br_pins = {row["path"].rsplit("/", 1)[-1]: row for row in stage0["build"]["escape_builds"]}
    verify(br_pins[reader.name], reader)
    args = [*archived.FLAGS, "-I", str(ROOT / "scripts"), "-I", str(BUILD),
            str(reader), "-o", str(REPAIR)]
    checked_command(args, end)
    assert stage0["top"] == freeze["top"] == 24
    return dict(local=local, basin=dict(commit=BR_COMMIT, command=args, sources=included,
                                      generated_source=pin(reader), top=stage0["top"],
                                      binary=verify(br_pins[REPAIR.name], REPAIR)))


def build_short_scout(end):
    """Fit the co2012 scout's width ladder into short retry budgets."""
    name = BUILD / "sr2070-scout"
    source = BUILD / "sr2070_scout.cpp"
    text = (BUILD / "sd2065_scout.cpp").read_text()
    for old, new in (
        ("i < 12 && !spaces.empty()", "i < 6 && !spaces.empty()"),
        ("ReferenceWidth, 25,", "ReferenceWidth, std::min(12.0, budget / 21),"),
        ("size, 2.0 / spaces.size(),", "size, std::min(6.0, budget / 22) / spaces.size(),"),
        ("epoch(current, size, 20,", "epoch(current, size, std::min(18.0, budget / 8),"),
    ):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    source.write_text(text)
    args = [*archived.FLAGS, "-I", str(ROOT / "scripts"), str(source), "-o", str(name)]
    checked_command(args, end)
    return dict(binary=pin(name), source=pin(source), command=args)
