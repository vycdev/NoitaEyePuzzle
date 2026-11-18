"""Rebuild the pinned 1393 engine and apply CARDSCALE43's capacity patch."""
import hashlib
from pathlib import Path

from cs1423_runtime import (OUT, PRECHECK, ROOT, WORK, begin, checkpoint, checked,
                            load, pin, timed, verify_pin)

NC = ROOT / "results/nodecost2_1393_20261117"
FAIR = ROOT / "results/fairgate_1386_20261117"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
PREFIX_ROWS = 20000


def compile_solver(tag, source):
    binary = WORK / tag
    result = timed("build_" + tag, ["clang++", "-O3", "-std=c++17",
                   "-Wno-deprecated-declarations", "-I", ROOT / "scripts",
                   source, "-o", binary], 60, PRECHECK)
    assert result["returncode"] == 0
    return pin(binary)


def prefix_run(binary, tag, path, historical, expected):
    output = WORK / "runs" / f"{tag}.json"
    child = timed(tag, [binary, path, output], 520, PRECHECK)
    assert child["returncode"] == 0 and child["watchdog"] is None, child
    assert load(output)["expanded"] == PREFIX_ROWS
    actual = Path(str(output) + ".expansions.jsonl")
    with actual.open("rb") as candidate, historical.open("rb") as archive:
        digest = hashlib.sha256()
        for i in range(PREFIX_ROWS):
            a, b = candidate.readline(), archive.readline()
            assert b.endswith(b"\n") and a == b, (tag, i+1)
            digest.update(a)
        assert not candidate.readline()
    assert digest.hexdigest() == expected, tag
    return dict(branch_log=pin(actual), records=PREFIX_ROWS, sha256=digest.hexdigest(),
                child=child)


def build():
    begin("BUILD", PRECHECK)
    freeze = load(FAIR / "GATE_FREEZE.json")
    historical = load(NC / "BUILD_fast.json")
    for spec in (freeze["source"], historical["patch"], *historical["headers"]):
        verify_pin(spec)
    assets = []
    for spec in freeze["tables"]:
        name = Path(spec["path"]).name
        original = (LANE1 / spec["path"]) if name.startswith("lm") else Path(spec["path"])
        assets.append(checked(spec, original, WORK / "assets" / name))
    original = WORK / "fast1393.cpp"
    child = timed("patch1393", ["patch", "-s", "-o", original,
                  ROOT / freeze["source"]["path"], "-i", ROOT / historical["patch"]["path"]],
                  10, PRECHECK)
    assert child["returncode"] == 0
    verify_pin(historical["source"], original)
    binary = compile_solver("fast1393", original)
    info = load(NC / "STAGE2.json")
    packet = info["runs"]["fast"]["en1"]["input"]
    named = LANE1 / packet["path"]
    verify_pin(packet, named)
    lines = named.read_text().splitlines()
    lines[-6] = str(WORK / "assets/lm_en.bin")
    lines[-3] = str(WORK / "assets/S_en.bin")
    path = WORK / "inputs/pin29.txt"
    path.write_text("\n".join(lines) + "\n")
    reference = LANE1 / "generated/nc1393/outputs/fast_en1.json.expansions.jsonl"
    expected = info["checks"]["en1"]["sha256"]
    original_check = prefix_run(WORK / "fast1393", "pin_original29", path, reference, expected)
    checkpoint("BUILD_1393", source=pin(original), binary=binary, input=pin(path),
               historical_input=pin(named), reference_prefix=expected, assets=assets,
               pin_check=original_check)


def resize():
    begin("RESIZE", PRECHECK)
    original = WORK / "fast1393.cpp"
    source = WORK / "fast43.cpp"
    patch = ROOT / "scripts/cs1423_capacity.patch"
    child = timed("patch43", ["patch", "-s", "-o", source, original, "-i", patch],
                  10, PRECHECK)
    assert child["returncode"] == 0
    resized = compile_solver("fast43", source)
    info = load(OUT / "BUILD_1393.json")
    reference = LANE1 / "generated/nc1393/outputs/fast_en1.json.expansions.jsonl"
    match = prefix_run(WORK / "fast43", "pin_resized29", WORK / "inputs/pin29.txt",
                       reference, info["reference_prefix"])
    checkpoint("RESIZE", source=pin(source), binary=resized, patch=pin(patch),
               header=pin(ROOT / "scripts/cs1423_fast.h"), pin_check=match)


if __name__ == "__main__":
    import sys
    {"base": build, "resize": resize}[sys.argv[1]]()
