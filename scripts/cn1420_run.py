"""Supervise bounded synthetic CLAUSELEAN practice runs on macOS."""
from contextlib import closing
import ctypes
from datetime import datetime, timezone
from pathlib import Path
import os
import select
import shutil
import signal
import subprocess
import sys
import time

from sc1409_replay_io import pin, read, write

WORK = Path("generated/cn1420")
OUT = Path("results/clauselean_1420_20261118")
HISTORY = Path("results/clause716_1409_20261118")
PRIOR = Path("results/bankexact_1415_20261118")
STOCK = WORK / "stock/sc1409_sat.pyc"
POOL = Path("scripts/cn1420_pool.py")
LANE3 = Path("/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/sc1409/runs")
EN1 = Path("/Users/vycdev/code/NoitaEyePuzzle/generated/fg1398")
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
GIB = 1 << 30
HARD = 14400
RESERVE = 180
PLANTS = ("EN_a", "EN_c", "cr_en1", "cr_fi0", "Q25_EN", "Q25_FI")
NULLS = ("gate_null", "Q25_null")
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def configure():
    for folder in ("tmp", "cache", "stock", "inputs", "outputs", "assets"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    ignore = WORK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n")
    for var in ("TMPDIR", "TMP", "TEMP"):
        os.environ[var] = str((WORK / "tmp").resolve())
    os.environ.update(XDG_CACHE_HOME=str((WORK / "cache").resolve()),
                      CLANG_MODULE_CACHE_PATH=str((WORK / "cache/clang").resolve()),
                      PYTHONDONTWRITEBYTECODE="1",
                      PYTHONPATH=str(Path("scripts").resolve()))
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    start = OUT / "START.json"
    if not start.exists():
        now = datetime.now(timezone.utc)
        # The initial command recorded UTC and df before any research child.
        first = datetime.fromisoformat("2026-11-18T13:56:06+00:00")
        write(start, dict(utc=first.isoformat(), first_awake_sample_utc=now.isoformat(),
                          start_awake=awake() - (now - first).total_seconds(),
                          available_kib_initial_df=69600000, free_bytes=shutil.disk_usage(WORK).free,
                          hard_seconds=HARD, disk_floor_bytes=6 * GIB, worker_limit=2,
                          watchdog_rss_bytes=4 * GIB))


def deadline():
    return read(OUT / "START.json")["start_awake"] + HARD


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=awake() - read(OUT / "START.json")["start_awake"],
               remaining_seconds=deadline() - awake(), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), round(row["awake_seconds"], 2), flush=True)
    return row


def begin(stage):
    row = checkpoint(f"STAGE{stage}_START")
    need(row["remaining_seconds"] > RESERVE, "four-hour awake cap")
    need(row["free_bytes"] >= 6 * GIB, "free disk below 6 GiB")


def checked(item, path=None):
    path = Path(item["path"] if path is None else path)
    observed = pin(path)
    need(all(observed[k] == item[k] for k in ("bytes", "sha256")), f"pin differs: {path}")
    return path


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def children(jobs):
    """Launch at most two single-threaded children and reap each with wait4."""
    need(1 <= len(jobs) <= 2, "invalid worker batch")
    active, records = {}, {}
    with closing(select.kqueue()) as queue:
        try:
            for tag, argv, cap in jobs:
                free = shutil.disk_usage(WORK).free
                start = awake()
                need(free >= 6 * GIB, f"{tag}: free disk below 6 GiB")
                need(start + cap < deadline() - RESERVE, f"{tag}: insufficient awake time")
                log = WORK / "outputs" / f"{tag}.log"
                command = list(map(str, argv))
                launched_utc = utc()
                with log.open("w") as stream:
                    child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                             start_new_session=True)
                record = dict(tag=tag, command=command, pid=child.pid, cap_seconds=cap,
                              start_awake=start, launched_utc=launched_utc,
                              free_bytes_before=free, sampled_rss_bytes=0, watchdog=None,
                              log_path=log)
                active[child.pid] = child, record
                try:
                    queue.control([select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                                 flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                                 fflags=select.KQ_NOTE_EXIT)], 1, 0)
                except ProcessLookupError:
                    pass
            while active:
                for pid, (child, row) in list(active.items()):
                    row["sampled_rss_bytes"] = max(row["sampled_rss_bytes"], resident(pid))
                    waited, status, usage = os.wait4(pid, os.WNOHANG)
                    if not waited and (row["sampled_rss_bytes"] >= 4 * GIB
                                       or awake() >= row["start_awake"] + row["cap_seconds"]):
                        row["watchdog"] = "memory" if row["sampled_rss_bytes"] >= 4 * GIB else "time"
                        if row["command"][3:4] == ["solve"]:
                            current = WORK / "outputs" / f"{row['tag']}.json"
                            saved = current.with_suffix(".watchdog.json")
                            if current.exists():
                                # A child writes atomically before searching for another certificate.
                                # Copy that checkpoint before issuing the kill.
                                shutil.copyfile(current, saved)
                            else:
                                write(saved, dict(status="STOPPED_BEFORE_FIRST_SNAPSHOT", certificates=[]))
                            row["saved_before_kill"] = pin(saved)
                        try:
                            os.killpg(pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        waited, status, usage = os.wait4(pid, 0)
                    if waited:
                        child.returncode = os.waitstatus_to_exitcode(status)
                        if usage.ru_maxrss >= 4 * GIB:
                            row["watchdog"] = "memory"
                        row.update(returncode=child.returncode, reaped=True,
                                   elapsed_seconds=awake() - row.pop("start_awake"),
                                   peak_rss_bytes=usage.ru_maxrss,
                                   cpu_seconds=usage.ru_utime + usage.ru_stime,
                                   log=pin(row.pop("log_path")))
                        write(WORK / "outputs" / f"{row['tag']}.timing.json", row)
                        records[row["tag"]] = row
                        del active[pid]
                if active:
                    remaining = min(row["start_awake"] + row["cap_seconds"]
                                    for _, row in active.values()) - awake()
                    queue.control([], 2, max(.001, min(.15, remaining)))
        finally:
            for child, _ in active.values():
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                child.wait()
    return records


def child(tag, command, cap):
    row = children([(tag, command, cap)])[tag]
    need(row["returncode"] == 0 and row["watchdog"] is None,
         f"{tag}: {row['watchdog'] or row['returncode']}, see {row['log']['path']}")
    return row


def stock_inputs():
    item = read(HISTORY / "RUN_en1_B.json")
    source = checked(item["input"], EN1 / "inputs/en1.txt")
    root = checked(item["root"], LANE3 / "practice_en1.root")
    return item, source, root


def sat_job(tag, solver, source, root, cap, limit, *options):
    output = WORK / "outputs" / f"{tag}.json"
    # Anchor the inner deadline immediately before the batch launches. The
    # watchdog independently limits each child from its actual launch.
    invoked = awake()
    return tag, [PYTHON, "-B", solver, "solve", "B", source, root, output,
                 f"{invoked + cap - 0.8:.9f}", str(limit), f"{invoked:.9f}", *options], cap


def asset(language, stem):
    return WORK / "assets" / f"{stem}_{language}.bin"


if __name__ == "__main__":
    configure()
    stage = sys.argv[1]
    try:
        import cn1420_stages
        cn1420_stages.run(stage)
    except Exception as error:
        if stage in {"0", "1", "2", "3", "4"}:
            checkpoint(f"STAGE{stage}_ERROR", status="ERROR", error=repr(error))
        raise
