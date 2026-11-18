"""Awake supervision and independent grading for CLAUSE716 practice cases."""
from dataclasses import replace
from datetime import datetime
import os
from pathlib import Path
import shutil
import sys

import sm1408_run as watchdog
from sc1409_replay_io import grade, native_input, parse, pin, read, write

WORK = Path("generated/sc1409")
OUT = Path("results/clause716_1409_20261118")
LANE1 = Path("/Users/vycdev/code/NoitaEyePuzzle")
PRACTICE = LANE1 / "generated/fg1398"
PAST = Path("results/freshgate716b_1398_20261118")
OLD_SAT = Path("results/satmove83_1408_20261118")
CASES = ("en0", "en1", "fi0", "fi1", "null_en0")
HARD = 14_400
RESERVE = 90
GIB = 1 << 30
ROOT_EXPORT = Path("generated/sm1408/root_export")
SAT = Path("scripts/sc1409_sat.py")
ROOT_CAP = 25
PYTHON = sys.executable
awake = watchdog.awake
utc = watchdog.utc

watchdog.WORK, watchdog.OUT = WORK, OUT
checkpoint = watchdog.checkpoint
log = watchdog.log


def local_environment():
    for key, folder in (("TMPDIR", "tmp"), ("TMP", "tmp"), ("TEMP", "tmp"),
                        ("XDG_CACHE_HOME", "cache"), ("PYTHONPYCACHEPREFIX", "cache")):
        os.environ[key] = str((WORK / folder).resolve())
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[key] = "1"


def deadline():
    return read(OUT / "START.json")["awake_clock"] + HARD - RESERVE


def stage_start(number):
    remaining = deadline() - awake()
    free = shutil.disk_usage(WORK).free
    checkpoint(f"STAGE{number}_START", hard_remaining_seconds=remaining, free_bytes=free)
    if remaining <= 0:
        raise TimeoutError("Four-hour awake cap, with final reporting reserve")
    if free < 6 * GIB:
        raise OSError("Free disk is below 6 GiB")


def checked(path, expected):
    item = pin(path)
    assert all(item[k] == expected[k] for k in ("bytes", "sha256")), path
    return item


def stage0():
    OUT.mkdir(exist_ok=True, parents=True)
    for folder in ("runs", "tmp", "cache"):
        (WORK / folder).mkdir(exist_ok=True, parents=True)
    start_path = OUT / "START.json"
    if not start_path.exists():
        first = datetime.fromisoformat("2026-11-18T08:32:25+00:00")
        now = utc()
        sample = awake()
        write(start_path, dict(utc=first.isoformat(), first_awake_sample_utc=now.isoformat(),
                               awake_clock=sample - max(0, (now - first).total_seconds()),
                               initial_df_available_kib=79_600_000,
                               sample_free_bytes=shutil.disk_usage(WORK).free,
                               hard_awake_seconds=HARD, workers=1,
                               solver_watchdog_rss_bytes=4 * GIB, disk_floor_bytes=6 * GIB))
    stage_start(0)
    input_receipt = PAST / "SEALED_INPUTS.json"
    source = {row["case"]: row for row in read(input_receipt)["rows"]}
    inputs = {case: checked(PRACTICE / "inputs" / f"{case}.txt", source[case]["input"])
              for case in CASES}
    try:
        # This is the stage-0 grading exception. No solver receives the answer.
        import fg1386_run as independent
        local_environment()
        path = PRACTICE / "answers/en0.json"
        answer_pin = checked(path, source["en0"]["answer"])
        planted = read(path)
        packet = independent.parse(inputs["en0"]["path"])
        independent.verify(planted, packet)
        round_trip = grade(parse(inputs["en0"]["path"]), planted, planted["plaintext"])
        assert round_trip["reencrypted"] == 9 and round_trip["correct"] == 1027
        del planted, packet

        historical = OLD_SAT / "RUN_check_card29_A_retry.json"
        sealed = read(historical)
        receipt_pin = checked(sealed["sealed"]["path"], sealed["sealed"])
        input_pin, root_pin, _ = read(receipt_pin["path"])
        input_pin = checked(input_pin["path"], input_pin)
        root_pin = checked(root_pin["path"], root_pin)
        output = WORK / "runs/replay1408.json"
        timing = watchdog.run("replay1408", [PYTHON, "-B", "scripts/sc1409_replay_sat.py",
                                            "A", input_pin["path"], root_pin["path"],
                                            output, "60", "1"], 60, deadline())
        assert timing["watchdog"] is None
        raw = read(output)
        assert raw["status"] == "KEY_LIMIT" and len(raw["keys"]) == 1
        replay = grade(parse(input_pin["path"]), raw["keys"][0])
        assert replay["text_sha256"] == sealed["first_grade"]["text_sha256"]
        assert replay["reencrypted"] == 9
        checkpoint("STAGE0", status="PASS", input_manifest=pin(input_receipt), inputs=inputs,
                   round_trip=dict(answer=answer_pin, result=round_trip,
                                   reference=pin("scripts/fg1386_run.py")),
                   step1408=dict(receipt=pin(historical), historical_seal=receipt_pin,
                                 input=input_pin, root=root_pin, output=pin(output),
                                 timing=timing, result=replay, formula=raw["input_cnf"]))
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", inputs=inputs, error=repr(error))
        raise


def root_export(tag, case):
    stem = WORK / "runs" / tag
    known = [[x for x in row[:next((i for i, x in enumerate(row) if x is None), len(row))]]
             for row in case.crib]
    lengths = list(map(len, known))
    trimmed = replace(case, crib=known, ciphertext=[row[:length] for row, length
                                                    in zip(case.ciphertext, lengths, strict=True)])
    native_path, dump = stem.with_suffix(".root-input"), stem.with_suffix(".root")
    native_input(trimmed, native_path, ROOT_CAP)
    timing = watchdog.run(f"{tag}_root", [ROOT_EXPORT, native_path, dump, "root"],
                          ROOT_CAP, deadline(), grace=0.5)
    if timing["watchdog"] or not dump.exists():
        raise RuntimeError(f"Root export failed for {tag}")
    root = read(dump)
    if root["status"] not in ("UNSAT", "ROOT_COMPLETE"):
        raise RuntimeError(f"Root export is {root['status']} for {tag}")
    return dump, dict(input=pin(native_path), masks=pin(dump), timing=timing,
                      status=root["status"], prefix_lengths=lengths)


def count_plan(tags):
    if not (OUT / "STAGE1_START.json").exists():
        stage_start(1)
    frozen = read(OLD_SAT / "STAGE1.json")
    reference = checked(ROOT_EXPORT, frozen["binary"])
    result = {}
    for tag in tags:
        path = PRACTICE / "inputs" / f"{tag}.txt"
        expected = read(OUT / "STAGE0.json")["inputs"][tag]
        checked(path, expected)
        case = parse(path)
        assert (case.n, case.a, len(case.crib), len(case.names), sorted(case.moves)) == (29, 27, 9, 0, [0])
        assert sum(x is not None for row in case.crib for x in row) == 449
        root, prep = root_export(f"practice_{tag}", case)
        output = WORK / "runs" / f"practice_{tag}.size"
        timing = watchdog.run(f"{tag}_count", [PYTHON, "-B", SAT, "size", "A", path,
                                               root, output], 300, deadline(), grace=0)
        measured = read(output) if output.exists() else {}
        result[tag] = dict(input=expected, prep=prep, timing=timing, **measured)
        if timing["watchdog"] or not measured:
            result[tag]["passes"] = False
        checkpoint("COUNT_" + tag, status="COUNTED" if measured else "CAPPED",
                   root_binary=reference, **result[tag])
    if tags == CASES:
        checkpoint("DIRECT_SIZE", status="COMPLETE", cases=result,
                   passes=all(row["passes"] for row in result.values()))


if __name__ == "__main__":
    local_environment()
    if sys.argv[1:] == ["stage0"]:
        stage0()
    elif sys.argv[1:2] == ["count"]:
        count_plan(tuple(sys.argv[2:]) or CASES)
