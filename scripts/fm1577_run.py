"""Freeze and execute the staged practice ladder with at most two children."""
import ctypes
from importlib.metadata import version
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from time import sleep

from fm1577_common import GIB, LAWS, OUT, PYTHON, ROOT, WORK, awake, read, replay, seen_entries, utc, write
from sc1409_replay_io import pin

CAP, CLOSEOUT = 1800, 180
SCRIPT = ROOT / "scripts/fm1577_worker.py"
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                ctypes.c_void_p, ctypes.c_int]


def mark(name, **data):
    row = dict(utc=utc(), awake_seconds=awake() - START["start_awake"],
               remaining_seconds=remaining(), free_bytes=shutil.disk_usage(WORK).free, **data)
    assert not (OUT / f"{name}.json").exists()
    write(OUT / f"{name}.json", row)
    print(name, data.get("status", ""), round(row["awake_seconds"], 2), flush=True)
    return row


def remaining():
    return START["start_awake"] + START["hard_awake_seconds"] - awake()


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def freeze():
    import fm1577_worker
    import numpy
    import pysolvers
    stage0, toys = read(OUT / "STAGE0.json"), read(OUT / "TOYS.json")
    assert stage0["status"] == toys["status"] == "PASS"
    for item in stage0["pins"]:
        assert pin(item["local"]["path"]) == item["local"]
    assert remaining() > 600 + CLOSEOUT
    scripts = set(Path("scripts").glob("fm1577_*.py"))
    for module in tuple(sys.modules.values()):
        file = getattr(module, "__file__", None)
        if file and Path(file).resolve().is_relative_to(ROOT / "scripts"):
            scripts.add(Path(file).resolve().relative_to(ROOT))
    mark("STAGE1", status="FROZEN", toys=pin((OUT / "TOYS.json").relative_to(ROOT)),
         stage0=pin((OUT / "STAGE0.json").relative_to(ROOT)),
         files=[pin(path) for path in sorted(scripts | {(OUT / "PLAN.md").relative_to(ROOT)})],
         dependencies=dict(python=sys.version, numpy=version("numpy"), python_sat=version("python-sat"),
                           native=pin(pysolvers.__file__)),
         solver_seed=fm1577_worker.SEED)


def new_job(tag, law, lang, mode, cap=CAP, previous=None):
    name = f"{law.lower() if law == 'L1249' else law}-{lang}-{mode}"
    packet = WORK / "inputs" / f"{name}.json"
    root = WORK / "inputs/l1249-en-full.root.json" if law == "L1249" else None
    readout = WORK / "outputs" / f"{tag}.json"
    return dict(tag=tag, law=law, language=lang, mode=mode, packet=packet, root=root,
                readout=readout, cap=cap, previous=previous)


def launch(jobs):
    assert 1 <= len(jobs) <= 2
    active, timings = {}, {}
    try:
        for job in jobs:
            tag, cap = job["tag"], job["cap"]
            free = shutil.disk_usage(WORK).free
            if free < 6 * GIB:
                raise OSError(f"{tag}: {free} free bytes, below the six GiB disk floor")
            if remaining() < cap + CLOSEOUT:
                raise TimeoutError(f"{tag}: insufficient awake time for the {cap}s budget")
            output = job["readout"]
            assert not output.exists()
            log = WORK / "tmp" / f"{tag}.log"
            start, launched = awake(), utc()
            argv = list(map(str, [PYTHON, "-B", SCRIPT, job["law"], job["packet"], output, start,
                                  cap, job["root"] or "-", job["previous"] or "-"]))
            with log.open("w") as stream:
                process = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
            active[tag] = (process, start, launched, log, free, cap, 0)
        while active:
            for tag, (process, start, launched, log, free, cap, peak) in list(active.items()):
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                reason = None
                if not pid:
                    peak = max(peak, resident(process.pid))
                    if peak >= 4 * GIB:
                        reason = "memory"
                    elif awake() - start >= cap:
                        reason = "time"
                    else:
                        active[tag] = (process, start, launched, log, free, cap, peak)
                        continue
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                process.returncode = os.waitstatus_to_exitcode(status)
                del active[tag]
                peak = max(peak, usage.ru_maxrss)
                timings[tag] = dict(launched_utc=launched, finished_utc=utc(), budget_seconds=cap,
                                    elapsed_awake_seconds=awake() - start,
                                    cpu_seconds=usage.ru_utime + usage.ru_stime,
                                    peak_rss_bytes=peak, watchdog=reason,
                                    memory_exceeded=peak >= 4 * GIB,
                                    exit_code=process.returncode, reaped=True, launch_free_bytes=free,
                                    log=pin(log.relative_to(ROOT)))
            if active:
                sleep(.2)
    finally:
        for process, *_ in active.values():
            process.kill()
            process.wait()
    return timings


def record(jobs):
    timings = launch(jobs)
    # Seal the complete batch before opening any grading answers.
    marks = {job["tag"]: pin(job["readout"].relative_to(ROOT)) if job["readout"].exists()
             else None for job in jobs}
    mark("SEAL_" + jobs[0]["tag"], outputs=marks, timings=timings)
    results = []
    for job in jobs:
        tag, law, lang, mode = (job[k] for k in ("tag", "law", "language", "mode"))
        timing = timings[tag]
        run = read(job["readout"]) if marks[tag] else {}
        certificate = run.pop("certificate", None)
        status = run.get("status")
        if timing["memory_exceeded"]:
            status = "MEMORY_CAP"
        elif timing["watchdog"] == "time" or status == "CAPPED":
            status = "TIME_CAP"
        elif timing["exit_code"] != 0 or not status:
            status = "ERROR"
        result = dict(tag=tag, law=law, language=lang, mode=mode,
                      known=899 if mode == "partial" else 1027,
                      cards=29, readers="supplied floor", geometry="nine-message Eye geometry, untied",
                      status=status, timing=timing, solver=run, sealed_output=marks[tag])
        if certificate:
            packet = read(job["packet"])
            assert replay(packet, certificate, law) == 9
            result["replayed_messages"] = 9
            path = OUT / f"CERT_{tag}.json"
            write(path, certificate)
            result["certificate"] = pin(path.relative_to(ROOT))
            if mode == "null":
                parent = read(WORK / "inputs" / f"{law}-{lang}-full.json")
                result["changed_ciphertext_positions"] = sum(
                    x != y for body, check in zip(packet["ciphertext"], parent["ciphertext"], strict=True)
                    for x, y in zip(body, check, strict=True))
            else:
                answer = read(WORK / "answers" / f"{law.lower() if law == 'L1249' else law}-{lang}.json")
                seen = seen_entries(answer, packet["sites"])
                result["grade"] = dict(seen=len(seen), unseen=29 * 27 - len(seen),
                                       agreed=sum(certificate["T"][x][j] == answer["T"][x][j] for x, j in seen),
                                       exact_rows=sum(x == y for x, y in zip(certificate["T"], answer["T"], strict=True)),
                                       reset_slots=sum(x == y for x, y in zip(certificate["q"], answer["q"], strict=True)))
                if mode == "partial":
                    targets = [(actual, expected)
                               for row, truth, crib in zip(certificate["plaintext"], answer["plaintext"],
                                                           packet["crib"], strict=True)
                               for actual, expected, given in zip(row, truth, crib, strict=True)
                               if given is None]
                    assert len(targets) == 128
                    result["grade"].update(withheld_correct=sum(x == y for x, y in targets), withheld=128)
        mark("RUN_" + tag, **result)
        results.append(result)
    return results


def search():
    stage1 = read(OUT / "STAGE1.json")
    assert stage1["status"] == "FROZEN"
    for spec in stage1["files"] + [stage1["stage0"], stage1["toys"], stage1["dependencies"]["native"]]:
        assert pin(spec["path"]) == spec
    for item in read(OUT / "STAGE0.json")["pins"]:
        if item["local"]["path"].startswith("generated/fm1577/inputs/"):
            assert pin(item["local"]["path"]) == item["local"]

    mark("STAGE2_START")
    pilot, = record([new_job("pilot", "L1249", "en", "full", 600)])
    if pilot["status"] != "SAT":
        mark("STAGE2", status="FREE-SLOW", pilot=pilot["status"], ladder=[], nulls=[])
        mark("STAGE3", status="INELIGIBLE", reason="Pilot did not certify")
        mark("RESULT", status="FREE-SLOW")
        return

    winners, ladder, nulls = {}, {}, {}
    skip_fi = False
    for law in list(LAWS)[1:]:
        if law == "W8" and remaining() < 4 * CAP + 600 + CLOSEOUT + 10:
            skip_fi = True
            ladder[law] = ["TIME_DROP"]
            continue
        if remaining() < CAP + CLOSEOUT + 5:
            ladder[law] = ["TIME_LIMIT"]
            break
        batch = record([new_job(f"{law}-{lang}-full", law, lang, "full") for lang in ("en", "fi")])
        statuses = [row["status"] for row in batch]
        ladder[law] = statuses
        winners[law] = [row["language"] for row in batch if row["status"] == "SAT"]
        if any(s == "ERROR" for s in statuses):
            raise RuntimeError(f"Search execution error at {law}, see run receipts")
        if all(s in {"TIME_CAP", "MEMORY_CAP"} for s in statuses):
            break

    widest_any = next((law for law in reversed(winners) if winners[law]), None)
    widest_bilingual = next((law for law in reversed(winners) if len(winners[law]) == 2), None)
    to_shuffle = list(dict.fromkeys(law for law in (widest_any, widest_bilingual) if law))
    if to_shuffle:
        null_cap = CAP
        if remaining() < 2 * CAP + 600 + CLOSEOUT + 10 and widest_bilingual:
            skip_fi = True
            null_cap = 900
        if remaining() >= null_cap + CLOSEOUT + 5:
            batch = record([new_job(f"{law}-null", law, winners[law][0], "null", null_cap)
                            for law in to_shuffle])
            nulls = {row["law"]: row["status"] for row in batch}
        else:
            nulls = {law: "TIME_LIMIT" for law in to_shuffle}
    mark("STAGE2", status="COMPLETE", pilot=pilot["status"], ladder=ladder, nulls=nulls,
         widest_any=widest_any, widest_bilingual=widest_bilingual)

    mark("STAGE3_START")
    partial = {}
    alternative = None
    if widest_bilingual and nulls.get(widest_bilingual) in {"UNSAT", "UNSAT_ROOT", "TIME_CAP", "MEMORY_CAP"}:
        if remaining() >= CAP + CLOSEOUT + 5:
            law = widest_bilingual
            languages = ("en",) if skip_fi else ("en", "fi")
            batch = record([new_job(f"{law}-{lang}-partial", law, lang, "partial") for lang in languages])
            partial = {row["language"]: dict(status=row["status"], grade=row.get("grade"))
                       for row in batch}
            if skip_fi:
                partial["fi"] = {"status": "TIME_DROP"}
            wrong = next((row for row in batch
                          if row["status"] == "SAT" and row["grade"]["withheld_correct"] < 128), None)
            if wrong and remaining() >= 600 + CLOSEOUT + 5:
                lang = wrong["language"]
                alt, = record([new_job(f"{law}-{lang}-alternative", law, lang, "partial", 600,
                                       previous=WORK / "outputs" / f"{wrong['tag']}.json")])
                alternative = alt["status"]
            elif wrong:
                alternative = "TIME_LIMIT"
        else:
            partial = {"en": {"status": "TIME_LIMIT"}, "fi": {"status": "TIME_DROP"}}
        mark("STAGE3", status="COMPLETE", runs=partial, alternative=alternative)
    else:
        mark("STAGE3", status="INELIGIBLE", reason="No bilingual widened law with a silent matching shuffle",
             runs=partial, alternative=alternative)

    if "SAT" in nulls.values():
        verdict = "FREE-UNDERDETERMINED"
    elif widest_bilingual == "free":
        read_free = any(row["status"] == "SAT" and row["grade"]["withheld_correct"] >= 126
                        for row in partial.values())
        verdict = "FREE-READS" if read_free else "FREE-FULLTEXT"
    elif widest_bilingual:
        verdict = f"WIDTH-{widest_bilingual}"
    else:
        verdict = "NO-BILINGUAL-WIDTH"
    mark("RESULT", status=verdict, ladder=ladder, nulls=nulls, partial=partial, alternative=alternative)


def interrupt(signum, frame):
    raise InterruptedError(f"Received signal {signum}")


if __name__ == "__main__":
    assert Path.cwd() == ROOT and Path(sys.executable) == PYTHON
    START = read(OUT / "START.json")
    signal.signal(signal.SIGTERM, interrupt)
    for variable in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{variable}_NUM_THREADS"] = "1"
    os.environ.update(VECLIB_MAXIMUM_THREADS="1", PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
                      XDG_CACHE_HOME=str(WORK / "tmp"))
    command, = sys.argv[1:]
    if command == "freeze":
        freeze()
    elif command == "run":
        search()
    else:
        raise SystemExit(f"Unknown command: {command}")
