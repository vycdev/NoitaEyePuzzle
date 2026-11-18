"""Rebuild the unmodified capacity variants and reproduce the practice pins."""
import shutil
from pathlib import Path

from dm1424_packets import answer_path, case_path, render, verify, write_tracker
from dm1424_runtime import (OUT, PRECHECK, ROOT, WORK, begin, checkpoint, load, pin,
                            timed, verify_pin)

HIST = ROOT / "results/cardscale43_1423_20261118"
CONTROL = "1389_fi1"
CASES = ("1315001", "1315004", CONTROL)
ALL_CASES = ("1315001", "1315002", "1315003", "1315004", CONTROL)
SEEDS = {case: int(case) if case.isdigit() else 1389004003 for case in ALL_CASES}


def source_from_patch(tag, before, patch, expected):
    after = WORK / f"{tag}.cpp"
    patch_path = verify_path(patch)
    if not after.exists():
        timed(f"patch_{tag}", ["patch", "-s", "-o", after, before, "-i", patch_path],
              15, PRECHECK)
    verify_pin(expected, after)
    return after


def verify_path(spec):
    verify_pin(spec)
    return ROOT / spec["path"]


def compile_target(tag, source, *defines, deadline=PRECHECK):
    binary = WORK / tag
    child = timed(f"build_{tag}", ["clang++", "-O3", "-std=c++17",
                  "-Wno-deprecated-declarations", "-I", ROOT / "scripts", "-I", WORK,
                  *defines, source, "-o", binary], 100, deadline)
    assert child["returncode"] == 0 and child["watchdog"] is None
    return pin(binary)


def checked_copy(spec, target):
    source = verify_path(spec)
    shutil.copyfile(source, target)
    return verify_pin(spec, target)


def first_inputs():
    historic = load(HIST / "STAGE0.json")["conversions"]
    records = {}
    for case in ALL_CASES:
        record = historic[case]
        pkt = checked_copy(record["packet"], case_path(case))
        ans = checked_copy(record["answer"], answer_path(case))
        p, witness = load(case_path(case)), load(answer_path(case))
        text = verify(witness, p)
        assert len(text) == record["characters"]
        track = write_tracker(case, witness)
        records[case] = dict(packet=pkt, answer=ans,
                             tracker=verify_pin(record["tracker"], track))
    return records


def root_count(tag, case, packet, *, names=None, moves=None, seconds=100, deadline=PRECHECK,
               engine=None, flags=()):
    tracker = WORK / "answers" / f"{case}.truth"
    path = render(tag, packet, seconds=seconds, seed=SEEDS[case],
                  q=names, moves=moves, tracker=tracker)
    out = WORK / "runs" / f"{tag}.json"
    child = timed(tag, [WORK / (engine or f"root{packet['n']}"), path, out, *flags],
                  seconds, deadline)
    assert child["returncode"] == 0 and child["watchdog"] is None
    data = load(out)
    assert data["truth_survives"] and data["nodes"] == 0 and len(data["rows"]) == packet["a"]
    assert all(size >= 1 for size in data["rows"])
    return data, dict(input=pin(path), output=pin(out), child=child)


def branch_pin(engine="fast29", deadline=PRECHECK):
    historical = load(HIST / "BUILD_1393.json")
    path = WORK / "inputs" / "pin29.txt"
    if not path.exists():
        source = verify_path(historical["input"])
        path.write_text(source.read_text().replace("generated/cs1423/assets", "generated/dm1424/assets"))
    out = WORK / "runs" / f"pin_{engine}.json"
    child = timed(f"pin_{engine}", [WORK / engine, path, out], 750, deadline)
    assert child["returncode"] == 0 and child["watchdog"] is None
    expected = historical["pin_check"]
    assert load(out)["expanded"] == expected["records"]
    actual = verify_pin(expected["branch_log"], Path(str(out) + ".expansions.jsonl"))
    return dict(input=pin(path), records=expected["records"], branch_log=actual, child=child)


def run():
    begin("REBUILD", PRECHECK)
    base = load(ROOT / "results/fairgate_1386_20261117/GATE_FREEZE.json")
    fast = load(ROOT / "results/nodecost2_1393_20261117/BUILD_fast.json")
    for spec in fast["headers"]:
        verify_path(spec)
    assets = [checked_copy(local, WORK / "assets" / Path(local["path"]).name)
              for _, local in load(HIST / "BUILD_1393.json")["assets"]]
    original = source_from_patch("fast1393", verify_path(base["source"]),
                                 fast["patch"], fast["source"])
    resize = load(HIST / "RESIZE.json")
    verify_path(resize["header"])
    control = load(HIST / "STAGE0.json")["observed_29"]
    builds = {}
    wrapper = ROOT / "scripts/dm1424_root.cpp"
    for deck, spec in ((29, control), (43, resize)):
        tag = f"fast{deck}"
        source = source_from_patch(tag, original, spec["patch"], spec["source"])
        binary = compile_target(tag, source)
        verify_pin(spec["binary"], ROOT / binary["path"])
        builds[tag] = dict(source=pin(source), binary=binary,
                           root=compile_target(f"root{deck}", wrapper,
                                               f'-DDM1424_SOLVER="{source.name}"'))
    inputs = first_inputs()
    roots = {}
    for case in CASES:
        p = load(case_path(case))
        native, receipt = root_count(f"a_{case}", case, p)
        roots[case] = dict(rows=native["rows"], catalogue=native["catalogue"], **receipt)
        if case != "1315004":
            old = "pilot29" if case == CONTROL else "pilot43"
            expected = load(HIST / f"RUN_{old}.json")["move_domains"]
            assert native["rows"] == [entry["root_legal_rows"] for entry in expected], case
    checkpoint("ROOT_REPLAY", status="PASS", builds=builds, roots=roots)
    branch = branch_pin()
    assert branch["records"] == 20000
    assert checkpoint("STAGE0", status="PASS", assets=assets, builds=builds, inputs=inputs,
                      roots=roots, branch=branch)["awake_seconds"] <= PRECHECK


if __name__ == "__main__":
    run()
