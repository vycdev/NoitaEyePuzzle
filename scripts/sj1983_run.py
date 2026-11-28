"""Measure and run the synthetic Separator16 support SAT pilot."""
from datetime import datetime
import shutil
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/supportsat_1983_20261128"
WORK = OUT / "generated"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LAUNCHER = WORK / "sj1983_limit"


def checkpoint(label, **fields):
    start = read(OUT / "START.json")["start_awake"]
    record = dict(utc=utc(), awake_seconds=round(awake() - start, 3),
                  free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{label}.json", record)
    print(label, record.get("status"), record["awake_seconds"], flush=True)
    return record


def stage(number, allowance):
    start = read(OUT / "START.json")["start_awake"]
    now = awake()
    end = min(start + (10800 if number == 4 else 10560),
              (start if number == 0 else now) + allowance)
    free_disk()
    if now >= end:
        raise TimeoutError(f"Stage {number} awake limit reached")
    checkpoint(f"STAGE{number}_START", status="RUNNING", deadline_awake=end)
    return end


def run_native(command, deadline, **kwargs):
    free_disk()
    remaining = deadline - awake()
    if remaining <= 0:
        raise TimeoutError("Stage deadline reached before child launch")
    return subprocess.run(command, cwd=ROOT, check=True, timeout=remaining, **kwargs)


def batch(jobs, deadline):
    import mf1956_run as guard

    def launch(args, log, end, cap):
        free_disk()
        now = awake()
        if now >= end:
            raise TimeoutError("Stage deadline reached before worker launch")
        with log.open("xb") as stream:
            proc = subprocess.Popen(
                [LAUNCHER, str(5 << 30), str(cap), sys.executable, "-B", *map(str, args)],
                cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        return dict(process=proc, start=now, utc=utc(), cpu_outer=cap,
                    peak=0, threads=0, stdout=log)

    guard.launch = launch
    return guard.run_batch(jobs, deadline)


def intake(start_utc):
    import su1981_run as support
    from jl1966_cases import score
    from jl1966_run import frozen_packet, receipt
    from time import time

    start = datetime.fromisoformat(start_utc).timestamp()
    write(OUT / "START.json", dict(start_utc=start_utc, start_awake=awake() - (time() - start),
                                   hard_awake_seconds=10800, free_bytes=free_disk()))
    end = stage(0, 900)
    rows = {}
    try:
        run_native(["clang", "-O2", "scripts/jl1966_limit.c", "-o", LAUNCHER], end)
        fi = frozen_packet(WORK / "intake/FI1", 36, "FI1")
        old = read(ROOT / "results/crossbody_1978_20261128/STAGE0.json")
        verify(old["baseline"]["input"], fi)
        en_dir = WORK / "intake/EN1"
        historical = ROOT / "results/movesupport_1981_20261128"
        freeze = read(historical / "FREEZE.json")
        binary = en_dir / "su1981-v1"
        en_dir.mkdir(parents=True)
        copy = LANE2 / freeze["binary"]["path"]
        binary_source = verify(freeze["binary"], copy)
        shutil.copy2(copy, binary)
        prior = read(ROOT / "results/sitehit_1950_20261127/STAGE0.json")["plants"]["EN1"]
        specs = (prior["packets"]["plant"], prior["answer"])
        for spec in specs:
            verify(spec, LANE2 / spec["path"])
        case, answer = (read(LANE2 / spec["path"]) for spec in specs)
        packet, truth = support.support_packet(
            case["ciphertext"], answer["plaintext"], case["n"], case["a"],
            support.move_support(answer["separator_row"]), 24, "pattern")
        en = support.prepare(en_dir, packet)
        name = "EN1-plant-pattern"
        for label, spec in freeze["inputs"][name]["pins"].items():
            verify(spec, en[label])
        archived = read(historical / "STAGE1_SEAL.json")["cases"][name]["pins"]["keys"]
        verify(archived, LANE2 / archived["path"])
        cap = freeze["inputs"][name]["cpu_cap"]
        free_disk()
        with en["errors"].open("xb") as err:
            run_native(support.command(binary, en, cap, end, freeze["key_limit"]), end, stderr=err)
        verify(archived, en["keys"])
        rows["su1981-v1-EN1"] = support.grade(en, truth) | dict(
            archived_witness_matches=True, binary=binary_source)
        assert rows["su1981-v1-EN1"]["best"]["correct"] == 1027
        job = ("FI1", (ROOT / "scripts/cb1978_worker.py", "solve", fi, "first", "legacy", 900),
               fi.with_name("worker.log"), 900)
        process = batch([job], end)["FI1"]
        row = receipt(fi, process, 900)
        verify(old["archived_witness"], fi.with_name("witnesses.json"))
        score(row, "FI1")
        rows["jc1966-v2-FI1"] = row | dict(archived_witness_matches=True)
        assert row["read"] and row["reencrypted_messages"] == 9
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", cases=rows, error=repr(error))
        raise
    checkpoint("STAGE0", status="PASS", cases=rows)


if __name__ == "__main__":
    environment(WORK)
    intake(sys.argv[1])
