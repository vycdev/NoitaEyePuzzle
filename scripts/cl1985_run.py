"""Rebuild and replay the Separator16 native check on synthetic practice decks."""

from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from sb1982_pilot import grade_branch
from sb1982_run import make_packet
from su1981_run import COMPILE, case_paths, command, grade, move_support, prepare

OUT = ROOT / "results/corelearn_1985_20261128"
WORK = OUT / "generated"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
SB = ROOT / "results/supportbranch_1982_20261128"
SU = ROOT / "results/movesupport_1981_20261128"
SH = ROOT / "results/sitehit_1950_20261127"
LAUNCHER = WORK / "cl1985-limit"
BINARY = WORK / "sb1982-v1"
DECKS = ("EN1", "FI1")
GIB = 1 << 30


def checkpoint(name, **fields):
    origin = read(OUT / "START.json")["start_awake"]
    record = dict(utc=utc(), awake_seconds=round(awake() - origin, 3),
                  free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", record)
    print(name, record["status"], record["awake_seconds"], flush=True)
    return record


def begin(stage, allowance):
    started = read(OUT / "START.json")["start_awake"]
    path = OUT / f"STAGE{stage}_START.json"
    previous = read(path)
    if previous is None:
        now = awake()
        deadline = min(started + 10800, (started if stage == 0 else now) + allowance)
        checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=deadline)
    else:
        deadline = previous["deadline_awake"]
    remaining(deadline)
    return deadline


def remaining(deadline):
    free_disk()
    left = deadline - awake()
    if left <= 0:
        raise TimeoutError("Awake deadline reached")
    return left


def launch(args, end, cap, **kwargs):
    return subprocess.run([LAUNCHER, str(5 * GIB), str(cap), *args], cwd=ROOT,
                          check=True, timeout=remaining(end), **kwargs)


def input_ref(spec):
    local = ROOT / spec["path"]
    file = local if local.is_file() else LANE2 / spec["path"]
    verify(spec, file)
    return file


def practice(label, kind="plant"):
    spec = read(SH / "STAGE0.json")["plants"][label]
    return read(input_ref(spec["packets"][kind])), read(input_ref(spec["answer"]))


def native_check(binary, paths, cap, end, key_limit=1):
    with paths["errors"].open("w") as errors:
        launch(command(binary, paths, cap, end, key_limit), end, int(cap + 5), stderr=errors)
    status = read(paths["receipt"])
    assert status is not None, paths["receipt"]
    return status


def intake(start_utc):
    start = datetime.fromisoformat(start_utc).timestamp()
    write(OUT / "START.json", dict(utc=start_utc, start_awake=awake() - (time.time() - start),
                                  hard_awake_seconds=10800, free_bytes=free_disk(),
                                  memory_limit_bytes=5 * GIB, max_workers=2))
    end = begin(0, 900)
    rows, builds = {}, {}
    try:
        checked = read(ROOT / "results/supportsat_1983_20261128/FREEZE.json")["launcher"]
        shutil.copy2(ROOT / verify(checked)["path"], LAUNCHER)
        verify(checked, LAUNCHER)
        su_freeze, sb_freeze = (read(SU / "FREEZE.json"), read(SB / "PILOT_FREEZE.json"))
        su_binary = WORK / "su1981-v1"
        for proto, binary in ((su_freeze, su_binary), (sb_freeze, BINARY)):
            source = ROOT / verify(proto["source"])["path"]
            launch([shutil.which(COMPILE[0]), *COMPILE[1:], source, "-o", binary], end, 120)
            builds[binary.name] = dict(pin=pin(binary), source=proto["source"],
                                       archived_binary_matches=pin(binary)["sha256"] ==
                                       proto["binary"]["sha256"])
        su_seal = read(SU / "STAGE1_SEAL.json")["cases"]
        for label in DECKS:
            case, answer = practice(label)
            tag = f"{label}-plant-pattern"
            from su1981_run import support_packet

            packet, truth = support_packet(case["ciphertext"], answer["plaintext"],
                                           case["n"], case["a"],
                                           move_support(answer["separator_row"]), 24, "pattern")
            paths = prepare(WORK / "intake" / f"su-{tag}", packet)
            for field, spec in su_freeze["inputs"][tag]["pins"].items():
                verify(spec, paths[field])
            status = native_check(su_binary, paths, 120, end)
            archived = su_seal[tag]["pins"]["keys"]
            verify(archived, LANE2 / archived["path"])
            verify(archived, paths["keys"])
            result = grade(paths, truth)
            assert status["status"] == "KEY_LIMIT" and result["best"]["correct"] == 1027
            assert result["best"]["reencrypted_messages"] == 9
            rows[f"su-{tag}"] = dict(cpu_seconds=status["cpu_seconds"], status=status["status"],
                                     nodes=status["nodes"], keys=pin(paths["keys"]),
                                     grade=result["best"])
        cases = {case["tag"]: case for case in sb_freeze["cases"]}
        ladder = read(SB / "LADDER_SEAL.json")["outputs"]
        profile = read(SB / "PROFILE_SEAL.json")["outputs"]
        for tag in ("FI1-s12", "EN1-wrong1-01", "FI1-wrong2-01"):
            paths = case_paths(WORK / "intake" / tag)
            for field, spec in cases[tag]["pins"].items():
                shutil.copy2(LANE2 / spec["path"], paths[field])
                verify(spec, paths[field])
            archived = (ladder if tag == "FI1-s12" else profile)[tag]["keys"]
            verify(archived, LANE2 / archived["path"])
            status = native_check(BINARY, paths, cases[tag]["cap"], end)
            verify(archived, paths["keys"])
            if tag == "FI1-s12":
                case, answer = practice("FI1")
                _, truth = make_packet(case["ciphertext"], answer["plaintext"],
                                       case["n"], case["a"], 16, 24, "pattern")
                result = grade_branch(paths, truth)
                assert result["read"] and result["best"]["reencrypted_messages"] == 9
                proof = result["best"]
            else:
                assert status["status"] == "KEYLESS" and status["exhausted"]
                assert status["mechanical_keys"] == 0 and status["nodes"] == 1
                proof = None
            rows[tag] = dict(cpu_seconds=status["cpu_seconds"], status=status["status"],
                             nodes=status["nodes"], keys=pin(paths["keys"]), grade=proof)
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error), cases=rows, builds=builds)
        raise
    checkpoint("STAGE0", status="PASS", cases=rows, builds=builds, launcher=pin(LAUNCHER))


if __name__ == "__main__":
    environment(WORK / "cache")
    intake(sys.argv[1])
