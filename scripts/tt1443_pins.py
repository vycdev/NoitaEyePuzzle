"""Verify the 1439 freeze and reproduce its English practice trace prefix."""
from itertools import islice
from pathlib import Path
import subprocess

from tt1443_runtime import (OUT, STAGE0, WORK, checkpoint, child, git,
                           load, pin, verify)

BASE = Path("results/widemask43_1439_20261118")
FREEZE = BASE / "RUN_FREEZE.json"
OLD_COMMIT = "d94ae5e002fd494949dee5ef8ccd37ee96cd1490"
BASE_BINARY = Path("generated/wm1439/wm1439")
BASE_SOURCE = Path("generated/wm1439/wm1439.cpp")
TRACE = Path("generated/wm1439/outputs/1315001_90.json.expansions.jsonl")
PREFIX = WORK / "inputs/english_90_prefix.txt"


def status():
    return subprocess.check_output(
        [Path.home() / "eyeloop/longjob_runner.sh", "status"], text=True, timeout=45).strip()


def verify_tree(row):
    if isinstance(row, dict):
        if {"path", "sha256", "bytes"} <= row.keys():
            yield verify(row)
        else:
            for entry in row.values():
                yield from verify_tree(entry)
    elif isinstance(row, list):
        for entry in row:
            yield from verify_tree(entry)


def native(tag):
    return WORK / "outputs" / f"{tag}.json"


def trace(tag):
    return Path(f"{native(tag)}.expansions.jsonl")


def compare_prefix(first, second):
    with first.open("rb") as a, second.open("rb") as b:
        x, y = tuple(islice(a, 2000)), tuple(islice(b, 2000))
    assert len(x) == len(y) == 2000
    for index, (before, after) in enumerate(zip(x, y, strict=True), 1):
        assert before == after, f"first trace difference at record {index}"
    output = WORK / "outputs" / (second.name + ".prefix")
    output.write_bytes(b"".join(y))
    return pin(output)


def stage0():
    checkpoint("STAGE0_START", runner=status(), status="CHECKING")
    assert git("show", f"{OLD_COMMIT}:{FREEZE}").stdout == FREEZE.read_text()
    git("merge-base", "--is-ancestor", OLD_COMMIT, "origin/main")
    freeze = load(FREEZE)
    pins = list(verify_tree(freeze))
    checked_path = BASE / "CHECK_PINS_BUILD.json"
    assert git("show", f"{OLD_COMMIT}:{checked_path}").stdout == checked_path.read_text()
    old_build = load(checked_path)["result"]
    pins.extend(verify_tree([old_build["wide_source"], old_build["frozen_source"],
                             old_build["frozen_pins"]]))
    seal = load(BASE / "SEAL_1315001_90.json")
    reference = verify(next(row for row in seal["output_pins"] if Path(row["path"]) == TRACE))
    packet = Path(freeze["inputs"]["1315001_90"]["input"]["path"])
    lines = packet.read_bytes().splitlines(keepends=True)
    tracker, limit, order = lines[-1].split()
    assert limit == b"0"
    lines[-1] = b" ".join((tracker, b"2000", order)) + b"\n"
    PREFIX.write_bytes(b"".join(lines))
    tag = "frozen_prefix"
    timing = child(tag, [BASE_BINARY, PREFIX, native(tag)], 800, deadline=STAGE0)
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    assert load(native(tag))["status"] == "NODE_LIMIT"
    result = compare_prefix(TRACE, trace(tag))
    checkpoint("STAGE0", status="PASS", runner=status(), freeze=pin(FREEZE),
               commit=OLD_COMMIT, verified=pins, reference=reference, records=2000,
               input=pin(PREFIX), identical_prefix=result, timing=timing)


if __name__ == "__main__":
    try:
        stage0()
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", error=f"{type(exc).__name__}: {exc}",
                   runner=status())
        raise
