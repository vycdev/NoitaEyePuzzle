"""Workspace and frozen pc2106-v1 replay for the W4 large-move control."""

from pathlib import Path
import shutil
import struct
import time
import subprocess
import sys
from unittest.mock import patch

import pysolvers

import cp2106_engine as old
from cp2106_control import bounded_solve
from cp2106_intake import LANE1, P31, PRACTICE
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/w4proof_2110_20261130"
WORK = OUT / "generated"
ARCHIVE = ROOT / "results/controlproof_2106_20261130"
BUILD = WORK / "build"
START = OUT / "START.json"
SIZES = tuple(range(8, 17))
TRUTH = ("EN1", "FI1", "EN2", "FI2", "D1", "D2", "D3", "D4")
CONTROLS = ("W4", "tree-shuffle")


def elapsed():
    return awake() - read(START)["awake_start"]


def remaining():
    return 14400 - elapsed()


def checkpoint(name, **fields):
    row = dict(utc=utc(), elapsed_awake_s=round(elapsed(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["elapsed_awake_s"], flush=True)
    return row


def begin(name):
    if remaining() < 180:
        raise TimeoutError("Awake time reserved for closeout")
    checkpoint(name + "_START", status="RUNNING", disk_free_bytes=free_disk())


def install_inputs():
    old_plan = read(ARCHIVE / "PREREG.json")
    (WORK / "inputs").mkdir(exist_ok=True)
    items = {}
    for name in (*TRUTH, *CONTROLS):
        record = old_plan["archived_origins"][name]
        source = LANE1 / record["path"]
        verify(record, source)
        target = WORK / "inputs" / f"{name}.json"
        shutil.copyfile(source, target)
        items[name] = verify(record, target)
    return items


def load_input(name):
    return read(WORK / "inputs" / f"{name}.json")


def macho_payload(path):
    """Ignore the linker's build UUID and ad-hoc signature, compare all other bytes."""
    content = bytearray(path.read_bytes())
    assert content[:4] == bytes.fromhex("cffaedfe")
    count, = struct.unpack_from("<I", content, 16)
    offset = 32
    for _ in range(count):
        command, length = struct.unpack_from("<II", content, offset)
        assert length >= 8 and offset + length <= len(content)
        if command == 0x1B:  # LC_UUID
            assert length == 24
            content[offset + 8:offset + length] = bytes(16)
        if command == 0x1D:  # LC_CODE_SIGNATURE
            start, size = struct.unpack_from("<II", content, offset + 8)
            assert start > offset and start + size == len(content)
            content[start:] = bytes(size)
        offset += length
    return content


def baseline():
    begin("STAGE0")
    if elapsed() >= 1200:
        raise TimeoutError("Stage 0 replay exceeded its twenty-minute window")
    BUILD.mkdir(exist_ok=True)
    archived = read(ARCHIVE / "PREREG.json")
    sources = [verify(item) for item in archived["sources"]]
    backend = verify(read(ARCHIVE / "BUILDS.json")["backend"], pysolvers.__file__)
    checker = read(ARCHIVE / "CHECKER.json")
    original_source = ROOT / checker["source"]["path"]
    local_source = BUILD / "drat-trim.c"
    if original_source.is_file():
        verify(checker["source"], original_source)
        shutil.copyfile(original_source, local_source)
    else:
        subprocess.run(["curl", "-fsSL", "--max-time", "45", checker["url"],
                        "-o", str(local_source)], check=True, timeout=50)
    source = verify(checker["source"], local_source)
    binary = BUILD / "drat-trim"
    subprocess.run(["clang", "-O2", str(local_source), "-o", str(binary)], check=True, timeout=50)
    original_binary = ROOT / checker["executable"]["path"]
    historical_binary = verify(checker["executable"], original_binary)
    built = pin(binary)
    assert macho_payload(binary) == macho_payload(original_binary)
    packets = install_inputs()
    baseline_work = WORK / "baseline"
    baseline_work.mkdir(exist_ok=True)
    with patch.multiple(old, WORK=baseline_work, CHECKER=binary, CHECKER_SOURCE=local_source,
                        remaining=lambda: min(remaining(), 1200 - elapsed() + 120),
                        checkpoint=checkpoint):
        old.test_toys()
        historical = read(ARCHIVE / "TOYS.json")["rows"]
        new = read(OUT / "TOYS.json")["rows"]
        assert [(a["expected_keys"], a["status"], a["sheet"]["sha256"]) for a in historical] == [
            (a["expected_keys"], a["status"], a["sheet"]["sha256"]) for a in new]
        directory = baseline_work / "W4-8"
        row = bounded_solve(dict(load_input("W4"), width=8), directory, 100)
        archived_row = read(ARCHIVE / "STAGE2.json")["sheets"]["W4"]["rows"][0]
        assert row["status"] == archived_row["status"] == "KEYLESS"
        for label in ("cnf", "drat"):
            assert row["certificate"][label]["sha256"] == archived_row["certificate"][label]["sha256"]
        (directory / "formula.cnf").unlink()
        (directory / "refutation.drat").unlink()
    shutil.rmtree(baseline_work / "toys")
    assert elapsed() <= 1200
    checkpoint("STAGE0", status="PASS", rebuilt_checker=built, checker_source=source,
               historical_checker=historical_binary, identical_macho_payload=True,
               solver_backend=backend, source_pins=sources, packets=packets, toy_matches=24,
               w4_8=row, proof_and_formula_match=True)


if __name__ == "__main__":
    assert sys.argv[1:] == ["baseline"]
    if not START.exists():
        write(START, dict(utc="2026-11-30T02:02:47Z", recorded_utc=utc(),
                          awake_start=awake() - (time.time() - 1796004167),
                          awake_cap_s=14400, workers=1))
    environment(WORK / "tmp")
    baseline()
