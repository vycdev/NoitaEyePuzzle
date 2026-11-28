"""Run the bounded Separator16 practice experiments and save replay receipts."""

import argparse
from datetime import datetime
import json
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from su1981_run import (COMPILE, OUT as PREVIOUS, case_paths, command, development,
                        grade, prepare, support_packet)

OUT = ROOT / "results/supportbranch_1982_20261128"
WORK = OUT / "generated"
SOURCE = ROOT / "scripts/sb1982_v1.cpp"
BINARY = WORK / "sb1982-v1"
HARD_AWAKE = 10800


def clock():
    now = awake()
    start = read(OUT / "START.json")
    return dict(utc=utc(), awake_clock=now, free_bytes=free_disk(),
                elapsed_awake=round(now - start["start_awake"], 3) if start else None)


def start_run(start_utc):
    now = clock()
    origin = now["awake_clock"] - (time.time() - datetime.fromisoformat(start_utc).timestamp())
    write(OUT / "START.json", dict(utc=start_utc, start_awake=origin, recorded=now,
                                  hard_awake_seconds=HARD_AWAKE, workers=2))


def begin(stage, allowance):
    path = OUT / f"{stage}_START.json"
    row = read(path)
    if row is None:
        now = clock()
        start = read(OUT / "START.json")
        origin = start["start_awake"] if stage == "STAGE0" else now["awake_clock"]
        row = now | dict(deadline_awake=min(origin + allowance, start["start_awake"] + HARD_AWAKE))
        write(path, row)
    check_launch(row["deadline_awake"])
    return row["deadline_awake"]


def checkpoint(stage, **fields):
    now = clock()
    write(OUT / f"{stage}.json", dict(**fields, checkpoint=now))
    print(f"{stage} {fields['status']} at {now['elapsed_awake']:.3f} awake seconds", flush=True)


def check_launch(end):
    free_disk()
    remaining = end - awake()
    if remaining <= 0:
        raise TimeoutError("Child launch would exceed the awake deadline")
    return remaining


def native(args, end, **kwargs):
    return subprocess.run([str(arg) for arg in args], cwd=ROOT,
                          timeout=check_launch(end), check=True, **kwargs)


def verify_archive():
    freeze = read(PREVIOUS / "FREEZE.json")
    for spec in (freeze["source"], freeze["prior_receipt"], *freeze["synthetic_inputs"],
                 *freeze["dependencies"]):
        verify(spec)
    return freeze


def intake(start_utc):
    start_run(start_utc)
    end = begin("STAGE0", 900)
    freeze = verify_archive()
    archived = read(PREVIOUS / "STAGE1.json")["cases"]
    tags = ("EN1-plant-pattern", "FI1-plant-pattern", "EN1-swapped-pattern")
    cases = {}
    binary = WORK / "su1981-replay"
    try:
        native([*COMPILE, ROOT / freeze["source"]["path"], "-o", binary], end)
        for tag, packet, truth in development():
            if tag not in tags:
                continue
            paths = prepare(WORK / "intake" / tag, packet)
            for name in ("input", "wire"):
                verify(freeze["inputs"][tag]["pins"][name], paths[name])
            with paths["errors"].open("w") as errors:
                native(command(binary, paths, 120, end, 1), end, stderr=errors)
            keys = verify(archived[tag]["pins"]["keys"], paths["keys"])
            result = grade(paths, truth)
            status = result["solver"]
            assert status["status"] == archived[tag]["solver"]["status"]
            cases[tag] = dict(status=status["status"], nodes=status["nodes"],
                              cpu_seconds=status["cpu_seconds"], keys=keys, best=result["best"])
        assert set(cases) == set(tags)
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error), cases=cases)
        raise
    checkpoint("STAGE0", status="PASS", cases=cases, binary=pin(binary),
               archived_binary_match=pin(binary)["sha256"] == freeze["binary"]["sha256"])


def make_packet(cipher, words, n, a, width, k, mode):
    packet, truth = support_packet(cipher, words, n, a, list(range(width)), k, mode)
    del packet["support"]
    return packet | {"support_in": [], "support_out": []}, truth


def prepare_branch(folder, packet, bridges=None):
    from bc1958_run import wire, zero_ranks
    from sb1982_opening import coordinates, prefix_bridges

    paths = case_paths(folder)
    write(paths["input"], packet)
    wire(paths["wire"], packet, zero_ranks(packet))
    rows = paths["wire"].read_text().splitlines(keepends=True)
    rows[4:4] = [coordinates(packet[k]) for k in ("support_in", "support_out")]
    rows.append(prefix_bridges(packet) if bridges is None else bridges)
    paths["wire"].write_text("".join(rows))
    return paths


def build_and_test():
    from sb1982_toys import validate

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1", 4500)
    native([*COMPILE, SOURCE, "-o", BINARY], end)
    results = validate(end)
    checkpoint("TOYS", status="PASS", toys=12, comparisons=len(results),
               exact_keys=sum(row["exact_keys"] for row in results), cases=results,
               source=pin(SOURCE), binary=pin(BINARY))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["intake", "toys"])
    parser.add_argument("--start")
    args = parser.parse_args()
    environment(WORK / "cache")
    if args.stage == "intake":
        intake(args.start)
    else:
        build_and_test()


if __name__ == "__main__":
    main()
