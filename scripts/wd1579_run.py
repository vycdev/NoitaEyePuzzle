"""Freeze and run the timed practice searches and independently grade sealed certificates."""
import ctypes
from importlib.metadata import version
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from sc1409_replay_io import pin
from wd1579_pins import OUT, WORK, local_pin

CLOSEOUT = 180
MAX_RUN = 1800
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                ctypes.c_void_p, ctypes.c_int]


def elapsed():
    return awake() - START["start_awake"]


def remaining():
    return START["hard_awake_seconds"] - elapsed()


def mark(name, **fields):
    data = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                remaining_seconds=round(remaining(), 3),
                free_bytes=shutil.disk_usage(WORK).free, **fields)
    destination = OUT / f"{name}.json"
    assert not destination.exists(), name
    write(destination, data)
    print(name, fields.get("status", ""), data["awake_seconds"], flush=True)
    return data


def freeze():
    import pysolvers
    import wd1579_toys
    import wd1579_worker

    stage0 = read(OUT / "STAGE0.json")
    toys = read(OUT / "TOYS.json")
    assert stage0["status"] == toys["status"] == "PASS"
    for row in stage0["pins"]:
        assert pin(row["local"]["path"]) == row["local"]
    scripts = {Path(__file__).resolve()}
    for value in tuple(sys.modules.values()):
        file = getattr(value, "__file__", None)
        if file and Path(file).resolve().is_relative_to(ROOT / "scripts"):
            scripts.add(Path(file).resolve())
    assert remaining() >= 900 + CLOSEOUT
    mark("STAGE1", status="FROZEN", stage0=local_pin(OUT / "STAGE0.json"),
         toys=local_pin(OUT / "TOYS.json"), plan=local_pin(OUT / "PLAN.md"),
         files=[local_pin(path) for path in sorted(scripts)],
         dependencies=dict(python=sys.version, numpy=version("numpy"),
                           python_sat=version("python-sat"), native=pin(pysolvers.__file__)),
         seeds=dict(toys=wd1579_toys.SEED, search=wd1579_worker.SEED))


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def job(tag, packet_name, cap, *, blocked=None, eager=False):
    law, language, _ = packet_name.split("-", 2)
    return dict(tag=tag, law=law, language=language, cap=cap, ceiling=(6 if eager else 4) * GIB,
                packet=WORK / "inputs" / f"{packet_name}.json", blocked=blocked, eager=eager,
                output=WORK / "outputs" / f"{tag}.json")


def launch(jobs):
    assert len(jobs) in (1, 2) and (len(jobs) == 1 or not any(x["eager"] for x in jobs))
    active, times = {}, {}
    try:
        for item in jobs:
            tag, cap = item["tag"], item["cap"]
            disk = shutil.disk_usage(WORK).free
            if disk < 6 * GIB:
                raise OSError(f"{tag}: {disk} bytes free, below the 6 GiB disk floor")
            if remaining() < cap + CLOSEOUT:
                raise TimeoutError(f"{tag}: {remaining():.1f}s left for a {cap}s search and closeout")
            assert not item["output"].exists()
            log = WORK / "tmp" / f"{tag}.log"
            started, launched = awake(), utc()
            script = "fm1577_worker.py" if item["eager"] else "wd1579_worker.py"
            argv = [PYTHON, "-B", ROOT / "scripts" / script, item["law"], item["packet"],
                    item["output"], started, cap]
            if item["eager"]:
                argv.append("-")
            argv.append(item["blocked"] or "-")
            with log.open("w") as stream:
                process = subprocess.Popen(list(map(str, argv)), stdout=stream, stderr=subprocess.STDOUT)
            active[tag] = dict(process=process, cap=cap, started=started, launched=launched, log=log,
                               disk=disk, ceiling=item["ceiling"], peak=0)
        while active:
            for tag, value in list(active.items()):
                process = value["process"]
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                reason = None
                if not pid:
                    value["peak"] = max(value["peak"], resident(process.pid))
                    if value["peak"] >= value["ceiling"]:
                        reason = "memory"
                    elif awake() - value["started"] >= value["cap"]:
                        reason = "time"
                    else:
                        continue
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                process.returncode = os.waitstatus_to_exitcode(status)
                del active[tag]
                peak = max(value["peak"], usage.ru_maxrss)
                times[tag] = dict(started_utc=value["launched"], finished_utc=utc(),
                                  budget_seconds=value["cap"], ceiling_bytes=value["ceiling"],
                                  elapsed_awake_seconds=awake()-value["started"],
                                  cpu_seconds=usage.ru_utime+usage.ru_stime, peak_rss_bytes=peak,
                                  watchdog="memory" if peak >= value["ceiling"] else reason,
                                  exit_code=process.returncode, reaped=True,
                                  launch_free_bytes=value["disk"], log=local_pin(value["log"]))
            if active:
                sleep(.2)
    finally:
        for value in active.values():
            process = value["process"]
            process.kill()
            process.wait()
    return times


def grade(packet, certificate, law, language):
    answer = read(WORK / "answers" / f"{law}-{language}.json")
    differences, withheld, correct = [], 0, 0
    for message, (given, guess, truth) in enumerate(zip(packet["crib"], certificate["plaintext"],
                                                        answer["plaintext"], strict=True), 1):
        for index, (g, x, y) in enumerate(zip(given, guess, truth, strict=True), 1):
            if g is None:
                withheld += 1
                correct += x == y
                if x != y:
                    differences.append([message, index, x, y])
    return dict(withheld=withheld, correct=correct, ratio=correct/withheld if withheld else None,
                threshold_pass=bool(withheld and correct*100 >= 98*withheld),
                differences=differences, answer_replays=replay(packet, answer, law))


def record(jobs):
    timings = launch(jobs)
    seals = {item["tag"]: local_pin(item["output"]) if item["output"].exists() else None
             for item in jobs}
    mark("SEAL_" + jobs[0]["tag"], outputs=seals, timings=timings)
    result = []
    for item in jobs:
        tag, law, language = (item[key] for key in ("tag", "law", "language"))
        run = read(item["output"]) if seals[tag] else {}
        certificate = run.pop("certificate", None)
        timing = timings[tag]
        status = run.get("status")
        if timing["watchdog"] == "memory":
            status = "MEMORY_CAP"
        elif timing["watchdog"] == "time" or status in {"SEARCHING", "CAPPED"}:
            status = "TIME_CAP"
        elif timing["exit_code"] or status is None:
            status = "ERROR"
        packet = read(item["packet"])
        row = dict(tag=tag, status=status, law=law, language=language, cards=packet["n"],
                   known=sum(x is not None for body in packet["crib"] for x in body),
                   readers="supplied floor", geometry="nine-message Eye geometry, untied",
                   mode="eager" if item["eager"] else "lazy", timing=timing, solver=run,
                   input=local_pin(item["packet"]), sealed_output=seals[tag])
        if certificate is not None:
            row["replayed_messages"] = replay(packet, certificate, law)
            assert row["replayed_messages"] == 9
            cert_path = OUT / f"CERT_{tag}.json"
            write(cert_path, certificate)
            row["certificate"] = local_pin(cert_path)
            if "null" not in tag:
                row["grade"] = grade(packet, certificate, law, language)
            if item["blocked"]:
                first = read(item["blocked"])["certificate"]["plaintext"]
                row["alternative_hidden_differences"] = sum(
                    a is None and b != c
                    for crib, old, new in zip(packet["crib"], first, certificate["plaintext"], strict=True)
                    for a, b, c in zip(crib, old, new, strict=True))
                assert row["alternative_hidden_differences"] > 0
        if timing["log"]["bytes"]:
            row["log_tail"] = Path(timing["log"]["path"]).read_text(errors="replace")[-4000:]
        result.append(mark(f"RUN_{tag}", **row))
    return result


def summary(result):
    return {"tag": result["tag"], "status": result["status"],
            "receipt": f"RUN_{result['tag']}.json"}


def alternate(result, packet_name, eager=False):
    if result["status"] != "SAT" or not result["grade"]["differences"]:
        return {"status": "NOT_NEEDED" if result["status"] == "SAT" else "NO_CERTIFICATE"}
    if remaining() < 600 + CLOSEOUT + 2:
        return {"status": "TIME_LIMIT"}
    tag = result["tag"]
    follow, = record([job(tag + "-alternate", packet_name, 600, eager=eager,
                          blocked=WORK / "outputs" / f"{tag}.json")])
    return summary(follow)


def search():
    frozen = read(OUT / "STAGE1.json")
    for item in frozen["files"] + [frozen["plan"], frozen["stage0"], frozen["toys"],
                                   frozen["dependencies"]["native"]]:
        assert pin(item["path"]) == item
    # Evaluator-answer pins were checked by freeze. Verify solver inputs only.
    for item in read(OUT / "STAGE0.json")["pins"]:
        row = item["local"]
        if "/inputs/" in row["path"]:
            assert pin(row["path"]) == row

    mark("STAGE2_START")
    pilot, = record([job("pilot", "W4-en-full", 900)])
    passed = pilot["status"] == "SAT"
    mark("STAGE2", status="PASS" if passed else "LAZY-SLOW", pilot=summary(pilot))
    mark("STAGE3_START")
    early_drop_w8 = remaining() < 1800 + 900 + 1200 + 1800 + 600 + 1800 + CLOSEOUT + 10
    drop_fi = early_drop_w8 and remaining() < 1800 + 900 + 1200 + 1800 + 600 + CLOSEOUT + 10
    null_cap = 600 if drop_fi and remaining() < 1800 + 900 + 600 + 1800 + 600 + CLOSEOUT + 10 else 900
    langs = ("en",) if drop_fi else ("en", "fi")
    run899, alts = {}, {}
    if passed:
        jobs = [job(f"W4-{lang}-899", f"W4-{lang}-partial", MAX_RUN) for lang in langs]
    else:
        jobs = [job("W4-en-899-eager", "W4-en-partial", MAX_RUN, eager=True)]
    if remaining() > MAX_RUN + CLOSEOUT + 2:
        for result in record(jobs):
            run899[result["language"]] = result
        for lang, result in run899.items():
            alts[lang] = alternate(result, f"W4-{lang}-partial", eager=not passed)
    null = {"status": "TIME_LIMIT"}
    if remaining() > null_cap + CLOSEOUT + 2:
        control, = record([job("W4-en-null899", "W4-en-null899", null_cap)])
        null = summary(control)
    marked = {lang: summary(row) for lang, row in run899.items()}
    if "fi" not in marked:
        marked["fi"] = {"status": "PILOT_FALLBACK" if not passed else "TIME_DROP"}
    if "en" not in marked:
        marked["en"] = {"status": "TIME_LIMIT"}
    mark("STAGE3", status="COMPLETE", runs=marked, alternates=alts, shuffle=null)

    mark("STAGE4_START")
    run770 = None
    read_en = run899.get("en", {}).get("status") == "SAT" and run899["en"]["grade"]["threshold_pass"]
    if passed and read_en and remaining() > MAX_RUN + CLOSEOUT + 2:
        run770, = record([job("W4-en-770", "W4-en-770", MAX_RUN)])
        alt770 = alternate(run770, "W4-en-770")
        mark("STAGE4", status="COMPLETE", run=summary(run770), alternate=alt770)
    else:
        alt770 = {"status": "NOT_RUN"}
        mark("STAGE4", status="PILOT_FALLBACK" if not passed else ("READ_GATE" if not read_en else "TIME_LIMIT"))

    mark("STAGE5_START")
    if passed and not early_drop_w8 and remaining() > MAX_RUN + CLOSEOUT + 2:
        w8, = record([job("W8-en-full", "W8-en-full", MAX_RUN)])
        mark("STAGE5", status="COMPLETE", run=summary(w8))
    else:
        mark("STAGE5", status="PILOT_FALLBACK" if not passed else "TIME_DROP")

    if not passed:
        verdict = "LAZY-SLOW"
    elif run770 and run770["status"] == "SAT" and run770["grade"]["threshold_pass"]:
        verdict = "W4-READS-770"
    elif any(x["status"] == "SAT" and x["grade"]["threshold_pass"] for x in run899.values()):
        verdict = "W4-READS-899"
    elif any(x["status"] == "SAT" for x in alts.values()):
        verdict = "W4-MUDDLE"
    elif run899 and all(x["status"] in {"TIME_CAP", "ROUND_CAP"} for x in run899.values()):
        verdict = "LAZY-FITS"
    else:
        verdict = "INCONCLUSIVE"
    mark("RESULT", status=verdict, pilot=summary(pilot), runs=marked, shuffle=null,
         alternates=alts, rung770=summary(run770) if run770 else None, alternate770=alt770)


def interrupt(signum, frame):
    raise InterruptedError(f"Received signal {signum}")


if __name__ == "__main__":
    assert Path.cwd() == ROOT and Path(sys.executable) == PYTHON
    START = read(OUT / "START.json")
    signal.signal(signal.SIGTERM, interrupt)
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ.update(VECLIB_MAXIMUM_THREADS="1", PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
                      XDG_CACHE_HOME=str(WORK / "cache"))
    {"freeze": freeze, "run": search}[sys.argv[1]]()
