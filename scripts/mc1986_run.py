"""Run the root-only support census on synthetic Separator16 puzzle decks."""

import argparse
from datetime import datetime
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from su1981_run import COMPILE

OUT = ROOT / "results/rootcensus_1986_20261128"
WORK = OUT / "generated"
CS = ROOT / "results/cubesplit_1984_20261128"
SU = ROOT / "results/movesupport_1981_20261128"
SB = ROOT / "results/supportbranch_1982_20261128"
BINARY = WORK / "mc1986-v1"
READER = WORK / "su1981-v1"
HARD = 10800
ALLOWANCE = {0: 900, 1: 3600, 2: 4500, 3: HARD}


def clock():
    now = awake()
    return dict(utc=utc(), awake_clock=now, free_bytes=free_disk(),
                elapsed_awake=round(now - read(OUT / "START.json")["start_awake"], 3))


def checkpoint(name, status, **fields):
    row = dict(status=status, checkpoint=clock(), **fields)
    write(OUT / f"{name}.json", row)
    print(name, status, row["checkpoint"]["elapsed_awake"], flush=True)
    return row


def remaining(end):
    free_disk()
    left = end - awake()
    if left <= 0:
        raise TimeoutError("Stage awake deadline reached")
    return left


def begin(stage):
    name = f"STAGE{stage}_START"
    row = read(OUT / f"{name}.json")
    if row is None:
        origin = read(OUT / "START.json")["start_awake"]
        base = origin if stage == 0 else awake()
        row = checkpoint(name, "RUNNING", deadline_awake=min(base + ALLOWANCE[stage], origin + HARD))
    end = row["deadline_awake"]
    remaining(end)
    return end


def native(args, end, **kwargs):
    return subprocess.run(list(map(str, args)), cwd=ROOT, check=True, timeout=remaining(end), **kwargs)


def rebuild(freeze, binary, end):
    source = ROOT / verify(freeze["source"])["path"]
    native([*COMPILE, source, "-o", binary], end)
    return verify(freeze["binary"], binary)


def archive_replay(binary, tag, spec, expected_witness, end, limit, restored=None):
    from su1981_run import case_paths, command

    paths = case_paths(WORK / "intake" / tag)
    for field in ("wire", "input"):
        candidate = None if restored is None else restored[field]
        paths[field] = ROOT / verify(spec["pins"][field], candidate)["path"]
    with paths["errors"].open("w") as errors:
        native(command(binary, paths, spec.get("cap", spec.get("cpu_cap")), end, limit), end,
               stderr=errors)
    status = read(paths["receipt"])
    return paths, status, verify(expected_witness, paths["keys"])


def intake(start):
    from cs1984_pilot import practice
    from sb1982_pilot import grade_branch
    from su1981_run import development, grade, prepare

    if not (OUT / "START.json").exists():
        now = awake()
        origin = now - (time.time() - datetime.fromisoformat(start).timestamp())
        write(OUT / "START.json", dict(utc=start, start_awake=origin, recorded_utc=utc(),
                                     initial_free_bytes=free_disk(), hard_awake_seconds=HARD,
                                     worker_limit=2))
    end = begin(0)
    rows, binaries = {}, {}
    try:
        cs, su = (read(folder / "FREEZE.json") for folder in (CS, SU))
        baseline = read(CS / "STAGE0.json")
        cs_binary = WORK / "cs1984-v1"
        binaries["cs1984-v1"] = rebuild(cs, cs_binary, end)
        binaries["su1981-v1"] = rebuild(su, READER, end)
        sb = read(SB / "PILOT_FREEZE.json")
        sb_binary = WORK / "sb1982-v1"
        binaries["sb1982-v1"] = rebuild(sb, sb_binary, end)
        verify(baseline["binary"], sb_binary)
        _, truth, _ = practice("FI1", 24)
        tag = "FI1-s12"
        archive = baseline["cases"][tag]
        paths, status, witness = archive_replay(sb_binary, tag,
            next(row for row in sb["cases"] if row["tag"] == tag), archive["witness"], end, 1)
        result = grade_branch(paths, truth)
        assert status["nodes"] == archive["nodes"] and result["best"]["correct"] == 1027
        rows[tag] = dict(nodes=status["nodes"], cpu_seconds=status["cpu_seconds"],
                         correct=1027, reencrypted_messages=9, witness=witness)
        tag = "FI1-plant-pattern"
        archive = read(SU / "STAGE1.json")["cases"][tag]
        spec = su["inputs"][tag]
        restored = None
        if not all((ROOT / p["path"]).exists() for p in spec["pins"].values()):
            packet = next(packet for name, packet, _ in development() if name == tag)
            restored = prepare(WORK / "restored" / tag, packet)
        paths, status, witness = archive_replay(READER, tag, su["inputs"][tag],
                                             archive["pins"]["keys"], end, 1, restored)
        result = grade(paths, truth)
        assert status["nodes"] == 1 and result["best"]["correct"] == 1027
        assert witness["sha256"] == rows["FI1-s12"]["witness"]["sha256"]
        rows[tag] = dict(nodes=status["nodes"], cpu_seconds=status["cpu_seconds"],
                         correct=1027, reencrypted_messages=9, witness=witness,
                         wire_regenerated=restored is not None)
        seal, pilot = read(CS / "PILOT_SEAL.json"), read(CS / "STAGE1.json")
        for tag in ("EN1-B8-1", "FI1-B8-1"):
            spec = next(row for row in cs["cases"] if row["tag"] == tag)
            paths, status, witness = archive_replay(cs_binary, tag, spec,
                                                 seal["outputs"][tag]["keys"], end, 1)
            archived = pilot["cases"][tag]
            assert status["nodes"] == archived["nodes"] == 1
            assert status["status"] == archived["status"] == "KEYLESS"
            assert status["exhausted"] and not status["mechanical_keys"] and status["root"] is None
            rows[tag] = dict(nodes=1, cpu_seconds=status["cpu_seconds"], witness=witness,
                             cube=spec["cube"], status=status["status"])
    except Exception as error:
        checkpoint("STAGE0", "FAIL", cases=rows, binaries=binaries, error=repr(error))
        raise
    checkpoint("STAGE0", "PASS", cases=rows, binaries=binaries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("intake", "freeze", "pilot", "full", "fresh-plan", "fresh", "close"))
    parser.add_argument("--start")
    parser.add_argument("--freeze-commit")
    args = parser.parse_args()
    free_disk()
    environment(WORK / "cache")
    if args.action == "intake":
        intake(args.start)
    else:
        import mc1986_census

        getattr(mc1986_census, args.action.replace("-", "_"))(args.freeze_commit)


if __name__ == "__main__":
    main()
