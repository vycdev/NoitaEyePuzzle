"""Check the open step 1581 English packet and repeat its step 1577 run."""
import os
import signal
import subprocess
import sys
from time import sleep

from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, encrypt, read, replay, utc, write
from fm1577_common import seen_entries
from gp1581_pack import DEV, copy_checks, distinct_adjacent, masks, materialize, packet_payload
from gp1581_pack import read_geometry
from gp1581_pilot import RUNS, SOLVER, resident, verify_worker
from gp1581_runtime import OUT as PREVIOUS
from gp1581_runtime import pin, resources

WORK = ROOT / "generated/ws1582"
OUT = ROOT / "results/w4scale_1582_20261122"
TAG = "W4-29-ENdev-floor"
CAP = 900
STAGE_CAP = 900
HARD_LIMIT = 10800


def checkpoint(name, start, **fields):
    elapsed = awake() - start
    write(OUT / f"{name}.json", dict(utc=utc(), elapsed_awake_seconds=elapsed,
                                    remaining_awake_seconds=HARD_LIMIT - elapsed, **fields))


def run_worker(packet, cap, stats):
    output = WORK / "open-en-replay.json"
    log = WORK / "open-en-replay.log"
    if output.exists() or log.exists():
        raise FileExistsError("Stage 0 already has replay evidence")
    if stats["disk_free_bytes"] < 6 * GIB or stats["free_plus_inactive_bytes"] < 7 * GIB:
        raise OSError("Below 6 GiB disk or 7 GiB free plus inactive memory at launch")
    started = awake()
    launched_utc = utc()
    argv = [PYTHON, "-B", SOLVER, "W4", packet, output, str(started), str(cap), "-", "-"]
    reason, sampled = None, 0
    with log.open("xb") as stream:
        process = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                stopped, status, usage = os.wait4(process.pid, os.WNOHANG)
                if stopped:
                    break
                rss = resident(process.pid)
                sampled = max(sampled, rss)
                if rss >= 6 * GIB or awake() - started >= cap:
                    reason = "MEMORY_CAP" if rss >= 6 * GIB else "TIME_CAP"
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                    break
                sleep(.2)
            process.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if process.returncode is None:
                process.kill()
                process.wait()
    peak = max(sampled, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    if peak >= 6 * GIB:
        reason = "MEMORY_CAP"
    timing = dict(status=reason or raw.get("status", "ERROR"), launch_utc=launched_utc,
                  finish_utc=utc(), cap_seconds=cap, elapsed_awake_seconds=awake() - started,
                  cpu_seconds=usage.ru_utime + usage.ru_stime, exit_code=process.returncode,
                  reaped=True, peak_rss_bytes=peak, launch_resources=stats,
                  build_and_root_seconds=raw.get("build_and_root_seconds"),
                  first_certificate_seconds=raw.get("first_model_seconds"),
                  initial_cnf=raw.get("initial_cnf"), output=pin(output) if output.exists() else None,
                  log=pin(log))
    return raw, timing


def checked(path, record):
    assert pin(path) == record, path
    return read(path)


def grade(material, key, answer):
    observed = seen_entries(answer, material["sites"])
    agreed = sum(key["T"][letter][slot] == answer["T"][letter][slot] for letter, slot in observed)
    assert agreed == len(observed)
    assert key["plaintext"] == answer["plaintext"]
    return dict(messages=replay(material, key, "W4"), letters=sum(LENGTHS),
                observed_entries=len(observed), agreed_entries=agreed,
                reset_slots_equal=sum(x == y for x, y in zip(key["q"], answer["q"], strict=True)))


def stage0(start):
    checkpoint("STAGE0_START", start, status="RUNNING", stage_cap_seconds=STAGE_CAP)
    details = {}
    try:
        generator = read(PREVIOUS / "GENERATOR.json")
        for record in generator["inputs"]:
            assert pin(ROOT / record["path"]) == record, record["path"]
        details["generator"] = pin(PREVIOUS / "GENERATOR.json")
        details["worker"] = verify_worker()
        manifest = read(PREVIOUS / "STAGE1.json")
        packet = checked(DEV / f"{TAG}.json", manifest["packets"][TAG])
        answer = checked(DEV / f"{TAG}.answer.json", manifest["answers"][TAG])
        prior = read(PREVIOUS / f"PILOT_{TAG}.json")
        prior_raw = checked(RUNS / f"{TAG}.json", prior["output"])
        material = materialize(packet, answer["plaintext"], packet["sites"])
        query = RUNS / f"{TAG}.input.json"
        assert read(query) == material
        details["open_input"] = pin(query)
        details["existing_certificate"] = grade(material, prior_raw["certificate"], answer)
        assert details["existing_certificate"]["messages"] == 9

        # This rebuild starts with the open planted key, so it checks the
        # packet serialization and geometry but cannot verify the seed draw.
        detector = generator["detector"]["build"]
        assert pin(ROOT / detector["path"]) == detector
        geo, branches = read_geometry()
        holes = set(map(tuple, branches[answer["source_draw"]["branch_index"]]))
        text, q, rows, readers = (answer[name] for name in ("plaintext", "q", "T", "sites"))
        cipher = encrypt(text, q, rows, readers)
        assert distinct_adjacent(cipher)
        rebuilt = packet_payload(TAG, "plant", cipher, geo, 29, "floor", masks())
        rebuilt_path = WORK / "open-en-rebuilt.json"
        write(rebuilt_path, rebuilt)
        assert rebuilt_path.read_bytes() == (DEV / f"{TAG}.json").read_bytes()
        details["open_key_rebuild"] = dict(byte_identical=True, opening_pairs=len(rebuilt["openings"]),
                                            rebuilt=pin(rebuilt_path),
                                            **copy_checks(geo, holes, text, cipher, q, rows))

        details["recorded_seed_rebuild"] = dict(
            status="BLOCKED", sealed_master_manifest_entry=generator["entropy"],
            reason="The manifest pins the shared master in the prohibited sealed directory. "
                   "The open answer gives draw indices and provenance but no development seed. "
                   "The public source-selection seed only selects books.")
        stats = resources()
        cap = min(CAP, start + STAGE_CAP - awake())
        if cap <= 0:
            raise TimeoutError("Stage 0 awake budget exhausted before launch")
        raw, details["worker_replay"] = run_worker(query, cap, stats)
        assert details["worker_replay"]["status"] == "SAT"
        assert details["worker_replay"]["exit_code"] == 0
        assert raw["initial_cnf"] == prior["initial_cnf"]
        details["new_certificate"] = grade(material, raw["certificate"], answer)
        assert details["new_certificate"]["messages"] == 9
    except (AssertionError, OSError, TimeoutError, ValueError) as error:
        details["check_error"] = f"{type(error).__name__}: {error}"
    checkpoint("STAGE0", start, status="STAGE0-FAIL", **details)
    print("STAGE0-FAIL", flush=True)


def interrupted(signum, frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


if __name__ == "__main__":
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    stage0(float(sys.argv[1]))
