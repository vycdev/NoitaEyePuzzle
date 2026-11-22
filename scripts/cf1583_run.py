"""Time, reap, seal and grade the ordered practice runs."""
from collections import defaultdict
from importlib.metadata import version
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

import pysolvers
from cf1583_pins import OUT, WORK, checkpoint, cuts_of, pin
from cf1583_worker import prefix_packet
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from wd1579_run import resident

START = read(OUT / "START.json")
END = START["start_awake"] + START["hard_awake_seconds"]
CLOSEOUT = 180
A_CAP, B_CAP, SECOND_CAP, NULL_CAP, NULL_FLOOR = 900, 1800, 900, 900, 600
PLANTS, NULLS, ALTERNATES = {}, {}, {}
SKIPS = {}


def available():
    return END - awake() - CLOSEOUT


def freeze():
    import cf1583_toys

    stage0, toys = (read(OUT / name) for name in ("STAGE0.json", "TOYS.json"))
    assert stage0["status"] == toys["status"] == "PASS"
    scripts = {Path(__file__).resolve()}
    for module in tuple(sys.modules.values()):
        file = getattr(module, "__file__", None)
        if file and Path(file).resolve().is_relative_to(ROOT / "scripts"):
            scripts.add(Path(file).resolve())
    checkpoint("STAGE1", status="FROZEN", plan=pin(OUT / "PLAN.md"), toys=pin(OUT / "TOYS.json"),
               stage0=pin(OUT / "STAGE0.json"), scripts=[pin(path) for path in sorted(scripts)],
               python=sys.version, python_sat=version("python-sat"), numpy=version("numpy"),
               native_solver=pin(Path(pysolvers.__file__)),
               seed=cf1583_toys.SEED)


def launch(tag, mode, packet, cap, prior=None):
    disk = shutil.disk_usage(WORK).free
    if disk < 6*GIB:
        raise OSError(f"{tag}: disk has {disk} free bytes, below 6 GiB")
    if cap <= 0 or available() < cap:
        raise TimeoutError(f"{tag}: {available():.1f}s left for a {cap:.1f}s search and closeout")
    out = WORK / "outputs" / f"{tag}-{mode}.json"
    log = WORK / "tmp" / f"{tag}-{mode}.log"
    assert not out.exists(), out
    start, started_utc = awake(), utc()
    argv = [PYTHON, "-B", ROOT / "scripts/cf1583_worker.py", mode, packet, out, start+cap, prior or "-"]
    with log.open("w") as stream:
        proc = subprocess.Popen(list(map(str, argv)), stdout=stream, stderr=subprocess.STDOUT)
    print(f"{tag} {mode} launched for {cap:.2f} s", flush=True)
    observed, watchdog, reaped = 0, None, False
    try:
        while True:
            pid, wait_status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                reaped = True
                break
            observed = max(observed, resident(proc.pid))
            if observed >= 4*GIB:
                watchdog = "memory"
            elif awake() - start >= cap:
                watchdog = "time"
            if watchdog:
                proc.kill()
                _, wait_status, usage = os.wait4(proc.pid, 0)
                reaped = True
                break
            sleep(.15)
    finally:
        if not reaped:
            proc.kill()
            _, wait_status, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(wait_status)
    elapsed = awake() - start
    peak = max(observed, usage.ru_maxrss)
    solver = read(out) if out.exists() else {}
    cert = solver.pop("certificate", None)
    status = solver.get("status", "ERROR")
    log_pin = pin(log)
    if peak >= 4*GIB:
        status, watchdog = "MEMORY_CAP", "memory"
    elif watchdog == "time":
        status = "TIME_CAP"
    elif proc.returncode:
        status = "ERROR"
    output_cert = None
    if cert is not None:
        assert replay(read(packet), cert, "W4") == 9
        # Retain and seal even a replaying model saved immediately before a cap.
        output_cert = OUT / f"CERT_{tag}-{mode}.json"
        write(output_cert, dict(packet=pin(packet), status=status, certificate=cert))
    record = dict(status=status, tag=tag, mode=mode, packet=pin(packet),
                  prior=pin(prior) if prior else None, solver=solver,
                  elapsed_awake_seconds=elapsed, cpu_seconds=usage.ru_utime+usage.ru_stime,
                  peak_rss_bytes=peak, cap_seconds=cap, watchdog=watchdog, exit_code=proc.returncode,
                  started_utc=started_utc, finished_utc=utc(), reaped=True, launch_free_bytes=disk,
                  log=log_pin, certificate=pin(output_cert) if output_cert else None)
    checkpoint(f"RUN_{tag}-{mode}", **record)
    if status == "ERROR":
        print(log.read_text()[-3000:], flush=True)
    return record, output_cert


def grade(tag, packet, certificate):
    """Only this post-run grader opens the evaluator copies."""
    stem = tag.rsplit("-", 1)[0]
    if stem.startswith("1577"):
        lang = stem.split("-")[-1]
        answer = read(WORK / "answers" / f"W4-{lang}-full.json")["crib"]
    else:
        answer = read(WORK / "answers" / f"{stem}.answer.json")["plaintext"]
    differences = []
    count = 0
    for i, (crib, guess, truth) in enumerate(zip(packet["crib"], certificate["plaintext"], answer,
                                                 strict=True), 1):
        for j, (known, x, y) in enumerate(zip(crib, guess, truth, strict=True), 1):
            assert known is None or x == y == known
            if known is None:
                count += 1
                if x != y:
                    differences.append([i, j, x, y])
    correct = count-len(differences)
    return dict(withheld=count, correct=correct, ratio=correct/count,
                whole_correct=1027-len(differences), differences=differences,
                threshold_pass=100*correct >= 98*count, exact_replay=True,
                matches_planted_text=not differences)


def pipeline(tag, shuffle_cap=None):
    packet_path = WORK / "inputs" / (tag + ".json")
    packet = read(packet_path)
    path = WORK / "inputs" / (tag + "-prefix.json")
    write(path, prefix_packet(packet))
    a, a_cert = launch(tag, "prefix", path, shuffle_cap or A_CAP)
    b, b_cert = None, None
    if a["status"] == "SAT":
        cap = B_CAP
        if shuffle_cap is not None:
            cap = shuffle_cap - a["elapsed_awake_seconds"] - .25
        if cap > 0:
            b, b_cert = launch(tag, "completion", packet_path, cap, a_cert)
    final = b["status"] if b else ("TIME_CAP" if a["status"] == "SAT" else a["status"])
    grade_row = None
    if b and b["status"] == "SAT" and shuffle_cap is None:
        grade_row = grade(tag, packet, read(b_cert)["certificate"])
    row = dict(status=final, law="W4", cards=29, readers="floor", geometry="nine-message Eye geometry",
               ties="untied", known=sum(cuts_of(packet["crib"])), packet=pin(packet_path),
               prefix=a, completion=b, grade=grade_row,
               total_budget_seconds=shuffle_cap or A_CAP+B_CAP)
    if any(record and record["status"] == "ERROR" for record in (a, b)):
        row["verdict"] = "RUN-ERROR"
    elif shuffle_cap and b_cert:
        row["verdict"] = "CRIB-UNDERDETERMINED"
    elif final.endswith("CAP"):
        row["verdict"] = "CRIB-PREFIX-WALL" if a["status"].endswith("CAP") else "CRIB-COMPLETION-WALL"
    elif grade_row and grade_row["threshold_pass"]:
        row["verdict"] = f"CRIB-READS-{row['known']}"
    else:
        row["verdict"] = final
    checkpoint(f"CASE_{tag}", **row)
    (NULLS if shuffle_cap else PLANTS)[tag] = row
    return row


def second(tag, reserve=0):
    item = PLANTS[tag]
    if item["status"] != "SAT":
        return
    if available() < SECOND_CAP + reserve:
        SKIPS[tag + "-second"] = "900 s plus reserved panel time unavailable"
        return
    packet = ROOT / item["packet"]["path"]
    first = ROOT / item["completion"]["certificate"]["path"]
    record, alternate = launch(tag, "second", packet, SECOND_CAP, first)
    differences = []
    if alternate:
        earlier = read(first)["certificate"]["plaintext"]
        later = read(alternate)["certificate"]["plaintext"]
        data = read(packet)
        differences = [[i, j, x, y]
                       for i, (line, other) in enumerate(zip(earlier, later, strict=True), 1)
                       for j, (x, y) in enumerate(zip(line, other, strict=True), 1) if x != y]
        assert differences and all(data["crib"][i-1][j-1] is None for i, j, _, _ in differences)
    ALTERNATES[tag] = dict(status=record["status"], run=record, differences=differences,
                          ciphertext_equivalent=bool(differences))
    checkpoint(f"SECOND_{tag}", **ALTERNATES[tag])


def run_null(tag, reserve=0):
    cap = NULL_CAP if available() >= NULL_CAP + reserve else NULL_FLOOR
    if available() < cap + reserve:
        SKIPS[tag] = "600 s plus reserved plant time unavailable"
        return
    pipeline(tag, shuffle_cap=cap)


def plant(tag, reserve=0):
    if available() < A_CAP + B_CAP + reserve:
        SKIPS[tag] = "full 900 s/1,800 s budgets plus reserve unavailable"
        return None
    result = pipeline(tag)
    second(tag, reserve)
    return result


def stage_start(number):
    checkpoint(f"STAGE{number}_START", status="RUNNING", research_seconds_left=available(),
               free_disk_bytes=shutil.disk_usage(WORK).free)


def stage_end(number, status="DONE", **fields):
    checkpoint(f"STAGE{number}", status=status, plants=list(PLANTS), shuffles=list(NULLS),
               second_text=list(ALTERNATES), skips=SKIPS, **fields)


def run():
    stage_start(2)
    pilot = pipeline("1577-en-899")
    stage_end(2, pilot_verdict=pilot["verdict"])

    stage_start(3)
    # The two development plants, both nulls, and the mandatory pilot null have
    # priority over the optional historical Finnish pair.
    dev_reserve = 2*(A_CAP+B_CAP+NULL_FLOOR)
    run_null("1577-en-shuffle-899", reserve=min(dev_reserve, max(0, available()-NULL_FLOOR-1)))
    assert "1577-en-shuffle-899" in NULLS
    second("1577-en-899", dev_reserve)
    plant("dev-en-899", reserve=A_CAP+B_CAP+2*NULL_FLOOR)
    plant("dev-fi-899", reserve=2*NULL_FLOOR)
    for lang, reserve in (("en", NULL_FLOOR), ("fi", 0)):
        run_null(f"dev-{lang}-shuffle-899", reserve=reserve)
    if pilot["verdict"] == "CRIB-PREFIX-WALL":
        SKIPS["1577-fi-899"] = "pilot phase A capped, so only development plants continue"
    elif available() < A_CAP+B_CAP+NULL_FLOOR:
        SKIPS["1577-fi-899"] = "optional historical Finnish pair dropped to preserve the deadline"
    else:
        plant("1577-fi-899", reserve=NULL_FLOOR)
        run_null("1577-fi-shuffle-899")
    stage_end(3)

    stage_start(4)
    qualified = [lang for lang in ("en", "fi")
                 if (PLANTS.get(f"dev-{lang}-899", {}).get("grade") or {}).get("threshold_pass")]
    if not qualified:
        stage_end(4, status="SKIPPED", reason="No development 899 case reached 98% withheld accuracy")
        return
    passing = [(899, lang) for lang in qualified]
    for lang in qualified:
        for rung in (770, 640, 512, 400):
            if lang == "fi" and available() < A_CAP+B_CAP+SECOND_CAP+NULL_CAP:
                SKIPS[f"dev-{lang}-{rung}"] = "Finnish ladder dropped under the overall deadline"
                break
            result = plant(f"dev-{lang}-{rung}", reserve=NULL_FLOOR)
            if not result or not (result["grade"] or {}).get("threshold_pass"):
                break
            passing.append((rung, lang))
    lowest, lang = min(passing, key=lambda row: row[0])
    control = f"dev-{lang}-shuffle-{lowest}"
    if control not in NULLS:
        run_null(control)
    stage_end(4, lowest=lowest, lowest_control=control)


def retain():
    removed = []
    for path in sorted(WORK.rglob("*")):
        if path.is_file() and path.stat().st_size > GIB and path.parent.name in {"tmp", "cache"}:
            removed.append(dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size))
            path.unlink()
    return dict(removed=removed, bytes_retained=sum(p.stat().st_size for p in WORK.rglob("*") if p.is_file()),
                retained=["pinned practice inputs", "masked splits", "certificates", "compact receipts"])


def conclude(error):
    reads = defaultdict(list)
    for tag, row in PLANTS.items():
        if (row["grade"] or {}).get("threshold_pass"):
            reads[row["known"]].append(tag)
    muddy = ([tag for tag, row in ALTERNATES.items() if row["ciphertext_equivalent"]]
             + [tag for tag, row in NULLS.items() if row["verdict"] == "CRIB-UNDERDETERMINED"])
    if muddy:
        verdict = "CRIB-UNDERDETERMINED"
    elif reads:
        verdict = f"CRIB-READS-{min(reads)}"
    else:
        verdicts = [row["verdict"] for row in PLANTS.values()]
        verdict = ("CRIB-COMPLETION-WALL" if "CRIB-COMPLETION-WALL" in verdicts
                   else "CRIB-PREFIX-WALL" if "CRIB-PREFIX-WALL" in verdicts else "NO-READ")
    children = [phase for row in (*PLANTS.values(), *NULLS.values())
                for phase in (row["prefix"], row["completion"]) if phase is not None]
    children.extend(row["run"] for row in ALTERNATES.values())
    own_usage = resource.getrusage(resource.RUSAGE_SELF)
    checkpoint("RESULT", status="DONE" if error is None else "INCOMPLETE", error=error,
               verdict=verdict, plant_tags=list(PLANTS), shuffle_tags=list(NULLS),
               second_text_tags=list(ALTERNATES), reads_by_rung=reads, underdetermined=muddy,
               skips=SKIPS, peak_rss_bytes=max((r["peak_rss_bytes"] for r in children), default=0),
               search_cpu_seconds=sum(r["cpu_seconds"] for r in children),
               search_awake_seconds=sum(r["elapsed_awake_seconds"] for r in children),
               controller_cpu_seconds=own_usage.ru_utime+own_usage.ru_stime, retention=retain())


def interrupt(signum, frame):
    raise InterruptedError(f"received signal {signum}")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGINT, interrupt)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    freeze()
    error = None
    try:
        run()
    except (OSError, TimeoutError) as failure:
        error = str(failure)
        raise
    finally:
        conclude(error)
