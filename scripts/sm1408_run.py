"""Awake-time supervision and checkpoints for the SATMOVE83 puzzle ladder."""
from contextlib import closing
import ctypes
from datetime import datetime, timezone
import os
from pathlib import Path
import select
import shutil
import struct
import subprocess
import sys
import time

from sm1408_io import BR, MB, MR, MV, OUT, SOURCE, WORK, grade, native_keys, parse, pin, read, verify, write

GIB = 1 << 30
HARD = 12600
CAPS = (900, 2400, 2100, 900, 3900, HARD)
FIRST = datetime.fromisoformat("2026-11-18T07:43:36+00:00")
PYTHON = sys.executable
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
TASKINFO = 4


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc)


def log(name, **fields):
    item = dict(event=name, utc=utc().isoformat(), awake_seconds=awake() - read(OUT / "START.json")["awake_clock"],
                **fields)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        import json
        stream.write(json.dumps(item) + "\n")
    return item


def checkpoint(name, **fields):
    item = log(name, status=fields.get("status"))
    item.update(fields)
    write(OUT / f"{name}.json", item)
    print(f"{name} {item.get('status', '')} ({item['awake_seconds']:.1f} awake s)", flush=True)
    return item


def begin(stage):
    disk = shutil.disk_usage(WORK).free
    target = OUT / f"STAGE{stage}_START.json"
    item = read(target) if target.exists() else checkpoint(
        f"STAGE{stage}_START", free_bytes=disk, cap_seconds=CAPS[stage])
    start = read(OUT / "START.json")["awake_clock"]
    deadline = start + min(item["awake_seconds"] + CAPS[stage], HARD - 90)
    if stage == 0:
        deadline = min(deadline, start + CAPS[stage])
    if awake() >= deadline:
        raise TimeoutError(f"stage {stage} exhausted its awake budget")
    return deadline


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, TASKINFO, 0, buffer, len(buffer))
    if size >= 16:
        return struct.unpack_from("=Q", buffer, 8)[0]
    return 0


def run(tag, argv, seconds, deadline, *, grace=3):
    disk = shutil.disk_usage(WORK).free
    if disk < 6 * GIB:
        raise RuntimeError(f"{tag}: only {disk / GIB:.2f} GiB free")
    launched = awake()
    end = min(launched + seconds + grace, deadline)
    if end <= launched or deadline - launched < seconds:
        raise TimeoutError(f"{tag}: {deadline - launched:.2f}s for {seconds}s child")
    env = os.environ.copy()
    env.update({k: str((WORK / "tmp").resolve()) for k in ("TMPDIR", "TMP", "TEMP")})
    env.update({k: str((WORK / "cache").resolve()) for k in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX")})
    env.update({k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")})
    logfile = WORK / "runs" / (tag + ".log")
    reason, peak = None, 0
    with logfile.open("w") as stream, subprocess.Popen(argv, env=env, stdout=stream,
                                                      stderr=subprocess.STDOUT) as child:
        log("launch", tag=tag, child=child.pid, cap_seconds=seconds, disk_free_bytes=disk)
        try:
            with closing(select.kqueue()) as queue:
                exit_event = select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                           flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                           fflags=select.KQ_NOTE_EXIT)
                try:
                    events = queue.control([exit_event], 1, 0)
                    while not events:
                        peak = max(peak, resident(child.pid))
                        remaining = end - awake()
                        if peak >= 4 * GIB or remaining <= 0:
                            reason = "memory" if peak >= 4 * GIB else "time"
                            child.kill()
                            break
                        events = queue.control([], 1, min(1, remaining))
                except ProcessLookupError:
                    pass
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
    result = dict(watchdog=reason, returncode=child.returncode, elapsed=awake() - launched,
                  cpu_seconds=usage.ru_utime + usage.ru_stime, sampled_rss_bytes=peak,
                  peak_rss_bytes=usage.ru_maxrss, disk_free_bytes=disk, log=pin(logfile))
    log("reaped", tag=tag, **result)
    if child.returncode and reason is None:
        raise RuntimeError(f"{tag}: {logfile.read_text()[-1800:]}")
    if usage.ru_maxrss >= 4 * GIB:
        result["watchdog"] = "memory"
    return result


def stage0():
    deadline = begin(0)
    files = []
    for folder, historical in ((MR, MV), (BR, MB)):
        files += [pin(folder / "BUILD.json"), verify(read(folder / "BUILD.json")["binary"])]
        if historical == MV:
            tags = ("prefix29", "toy_cert", "fi100_9moves_600", "en100_9moves_600",
                    "en100_9moves_1800", "fi100_3moves_600", "fi100_3moves_1800", "en100_deranged")
            for tag in tags:
                seal = folder / f"SEAL_{tag}.json"
                files += [pin(seal), *map(verify, read(seal)["files"])]
        else:
            tags = ("toy", "round_en", "round_fi", "check_fi9", "pilot_en9", "ladder_en_9_600",
                    "ladder_en_9_1800", "ladder_fi_3_600", "deranged")
            for tag in tags:
                seal = historical / "outputs" / f"{tag}.seal"
                files += [pin(seal), *map(verify, read(seal)["files"])]
    files += [pin(BR / f"{name}.json") for name in
              ("TRACE", "GRADE_check_fi9", "STAGE0", "STAGE2", "STAGE4")]
    files += [pin(MR / f"{name}.json") for name in
              ("FREEZE", "GRADE_fi100_9moves_600", "PREFIX", "HANDOFF")]
    files += list(map(pin, SOURCE.values()))
    files += [verify(item) for item in read(MR / "FREEZE.json")["tables"].values()]
    files += [verify(item) for item in read(MR / "FREEZE.json")["packets"].values()]
    files += [pin("scripts/nm1399_run.py")]
    unique = {str(Path(row["path"]).resolve()): row for row in files}
    checkpoint("PINS", status="PASS", files=list(unique.values()))

    rounds = {}
    for lang in ("en", "fi"):
        source = MB / f"inputs/round_{lang}.txt"
        result = WORK / "runs" / f"round_{lang}.json"
        timing = run(f"round_{lang}", [MV / "decode", source, result], 30, deadline)
        seal = [pin(source), pin(result), pin(str(result) + ".texts.jsonl")]
        write(result.with_suffix(".seal"), seal)
        verify(seal[-1])
        keys = native_keys(result)
        assert len(keys) == 1
        truth = parse(SOURCE[lang]).crib
        summary = grade(parse(source), keys[0], truth)
        assert summary["correct"] == 1027 and summary["reencrypted"] == 9
        rounds[lang] = dict(grade=summary, timing=timing, pinned_outputs=seal)
    checkpoint("STAGE0", status="PASS", round_trips=rounds)


def setup():
    for directory in (WORK / "runs", WORK / "tmp", WORK / "cache", OUT):
        directory.mkdir(exist_ok=True, parents=True)
    if not (OUT / "START.json").exists():
        now = utc()
        write(OUT / "START.json", dict(utc=FIRST.isoformat(), first_awake_sample_utc=now.isoformat(),
                                      awake_clock=awake() - max(0, (now - FIRST).total_seconds()),
                                      clock="CLOCK_UPTIME_RAW estimated back to first UTC check",
                                      hard_seconds=HARD, workers=1, disk_first_display="76 GiB",
                                      initial_sample_free_bytes=shutil.disk_usage(WORK).free))


if __name__ == "__main__":
    setup()
    stage0()
