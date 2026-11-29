"""Verify the archived puzzle scorer, descent and retained read, then build the escapes."""

from itertools import accumulate, chain
from pathlib import Path
import re
import shutil
import subprocess
import os

from dh2050_build import FLAGS
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/basinreach_2061_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
HISTORY = ROOT / "results/nearrepair_2059_20261129"
PR = ROOT / "results/peelrepair_2058_20261129"
DA = ROOT / "results/deckanneal_2046_20261128"
PROGRAM = BUILD / "br2061-v1"
DIAGNOSTIC = BUILD / "br2061-toy"
SCORE = BUILD / "nd2059-score.dylib"
WORKERS = 2


def marked_replace(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Expected one source marker {before!r}")
    return text.replace(before, after)


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2061 reached its measured-awake deadline")


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(stage, reserve=180):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - reserve
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end)
    return end


def models():
    protocol = read(PR / "PROTOCOL.json")
    return [ROOT / verify(row)["path"] for row in protocol["inputs"]
            if row["path"].endswith(("/en.lm", "/fi.lm"))]


def command(argv, end, cwd=ROOT, **kwargs):
    check(end)
    return subprocess.run(argv, cwd=cwd, check=True, timeout=min(150, end - awake()), **kwargs)


def stable_reader_output(blob):
    # The frozen native reader includes elapsed CPU fields in these two records.
    return re.sub(rb"^(exact|search) [0-9.eE+-]+ ", rb"\1 <cpu> ", blob, flags=re.MULTILINE)


def build(end):
    started = os.times()
    BUILD.mkdir(parents=True, exist_ok=True)
    da = read(DA / "FREEZE.json")["build"]
    compiler = command(["clang++", "--version"], end, capture_output=True, text=True).stdout.splitlines()[0]
    assert compiler == da["compiler"]
    mirror = WORK / "rebuild"
    archived = mirror / da["binary"]["path"]
    copied = mirror / "scripts/da2046_v1.cpp"
    copied.parent.mkdir(parents=True, exist_ok=True)
    archived.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "scripts/da2046_v1.cpp", copied)
    command(da["command"], end, cwd=mirror)
    rebuilt = [verify(da["binary"], archived)]

    frozen = {Path(item["path"]).name: item for item in read(HISTORY / "STAGE0.json")["builds"]["task_builds"]}
    for name in ("nd2059_reader.cpp", "nd2059_fixed_scorer.hpp"):
        shutil.copyfile(ROOT / verify(frozen[name])["path"], BUILD / name)
        verify(frozen[name], BUILD / name)
    builds = [
        ("nd2059-v1", BUILD / "nd2059_reader.cpp", []),
        (SCORE.name, ROOT / "scripts/nd2059_score_api.cpp",
         ["-dynamiclib", "-install_name", str(ROOT / frozen[SCORE.name]["path"])]),
    ]
    for name, source, flags in builds:
        command([*FLAGS, "-I", str(BUILD), *flags, str(source), "-o", str(BUILD / name)], end)
        rebuilt.append(verify(frozen[name], BUILD / name))

    retained = read(HISTORY / "STAGE2_SEAL.json")["jobs"]["en1-e16"]
    inp = ROOT / verify(retained["input"])["path"]
    expected = (ROOT / verify(retained["output"])["path"]).read_bytes()
    header, *lines = inp.read_text().splitlines()
    fields = header.split()
    fields[4] = str(end)
    packet = BUILD / "replay-e16.in"
    packet.write_text("\n".join([" ".join(fields), *lines]) + "\n")
    replayed = command([str(BUILD / "nd2059-v1"), *map(str, models())], end,
                       input=packet.read_bytes(), capture_output=True).stdout
    output = BUILD / "replay-e16.out"
    output.write_bytes(replayed)
    stable = BUILD / "replay-e16-stable.out"
    stable.write_bytes(stable_reader_output(replayed))
    assert stable.read_bytes() == stable_reader_output(expected), "Retained e=16 replay changed"
    assert b"final 0 1027 0\n" in replayed and b"witness 1027 " in replayed

    source = (BUILD / "nd2059_reader.cpp").read_text()
    source = marked_replace(source, '#include "nd2059_entry.hpp"', '#include "br2061_entry.hpp"')
    source = marked_replace(source, "nd_packet(packet, key, seed, start, budget, deadline, arm, limit);",
                            "br_packet(packet, key, seed, start, budget, deadline, arm, limit);")
    reader = BUILD / "br2061_reader.cpp"
    reader.write_text(source)
    for path, binary in ((reader, PROGRAM), (ROOT / "scripts/br2061_toy.cpp", DIAGNOSTIC)):
        command([*FLAGS, "-I", str(BUILD), str(path), "-o", str(binary)], end)
    finished = os.times()
    cpu = (finished.user + finished.system + finished.children_user + finished.children_system
           - started.user - started.system - started.children_user - started.children_system)
    return dict(compiler=compiler, rebuilt=rebuilt, replay=dict(
        input=pin(packet), output=pin(output), stable_output=pin(stable),
        archived_input=retained["input"], archived_output=retained["output"],
        comparison="Byte-identical after replacing only native exact/search elapsed-CPU fields",
        nine_body_read=True), escape_builds=list(map(pin, (reader, PROGRAM, DIAGNOSTIC))), cpu_s=round(cpu, 3))


def toy(end):
    fields = ("cards", "plants", "menus", "literal_endpoints", "native_trials", "improvements", "ties")
    result = command([str(DIAGNOSTIC)], end, capture_output=True, text=True)
    rows = [dict(zip(fields, map(int, line.split()), strict=True)) for line in result.stdout.splitlines()]
    assert [row["cards"] for row in rows] == [13, 17] and all(row["plants"] == 24 for row in rows)
    assert sum(row["improvements"] for row in rows) > 0 and sum(row["ties"] for row in rows) > 0
    return rows


if __name__ == "__main__":
    environment(WORK / "tmp")
    end = begin("STAGE0")
    before = os.times()
    info = build(end)
    rows = toy(end)
    after = os.times()
    write(WORK / "stage0_build_toy.json", dict(
        build=info, toys=rows, toy_cpu_s=after.children_user + after.children_system
        - before.children_user - before.children_system - info["cpu_s"]))
