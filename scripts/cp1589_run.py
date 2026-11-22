"""Supervise the frozen W4 practice pool, chooser, and prefix ladder."""
from collections import deque
from dataclasses import dataclass
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from cf1583_pins import cuts_of, pin
from cf1583_worker import prefix_packet
from cp1589_pins import OPEN, OUT, PILOT, PREV, RELEASE, RETAINED, RUNGS, WORK, checked_copy, checkpoint
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from wd1579_run import resident

K, PREFIX_CAP, POOL_CAP, PILOT_NULL_CAP = 12, 900, 900, 600
FULL_NULL_CAP, FI_CAP, CLOSEOUT = 900, 1800, 300
PILOT_LIMIT = 2700
ASSETS = WORK / "assets"
FLOOR, MINIMUM = -2.46, 1007
START = read(OUT / "START.json")
END = START["start_awake"] + START["hard_awake_seconds"]
DOSSIER = read(OUT / "STAGE0.json")


@dataclass
class Job:
    tag: str
    mode: str
    packet: Path
    cap: float
    prior: Path | None = None
    model: Path | None = None

    @property
    def label(self):
        model = "-plain" if self.mode == "pool" and self.model is None else ""
        return f"{self.tag}-{self.mode}{model}"

    @property
    def output(self):
        return WORK / "outputs" / f"{self.label}.json"


@dataclass
class Running:
    job: Job
    proc: subprocess.Popen
    elapsed_from: float
    started_utc: str
    disk: int
    log: Path
    second_memory: int | None
    sampled_peak: int = 0


def set_environment():
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(WORK / "tmp")
    os.environ.update(XDG_CACHE_HOME=str(WORK / "cache"),
                      CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"),
                      PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"),
                      PYTHONDONTWRITEBYTECODE="1")
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[key] = "1"


def memory_headroom():
    report = subprocess.check_output(["vm_stat"], text=True, timeout=5)
    size = int(re.search(r"page size of (\d+) bytes", report)[1])
    free = sum(int(re.search(rf"^Pages {state}:\s+(\d+)\.", report, re.M)[1])
               for state in ("free", "inactive"))
    return size * free


def start_job(job, second_memory, deadline):
    disk = shutil.disk_usage(WORK).free
    if disk < 6*GIB:
        raise OSError(f"{job.label}: {disk} available bytes, below 6 GiB")
    start = awake()
    if deadline - start < job.cap:
        raise TimeoutError(f"{job.label}: insufficient awake time for {job.cap:.1f}s")
    assert not job.output.exists(), job.output
    log = WORK / "tmp" / f"{job.label}.log"
    if job.mode == "prefix":
        call = ("cf1583_worker.py", "prefix", job.packet, job.output, start+job.cap, "-")
    else:
        call = ("cp1589_worker.py", job.mode, job.packet, job.output, start+job.cap,
                job.prior, K, job.model or "-", start)
    command = [str(PYTHON), "-B", str(ROOT / "scripts" / call[0]), *map(str, call[1:])]
    with log.open("w") as stream:
        proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
    print(f"Started {job.label} for {job.cap:.2f}s", flush=True)
    return Running(job, proc, start, utc(), disk, log, second_memory)


def finish(run, wait_status, usage, watchdog):
    job = run.job
    output = read(job.output) if job.output.exists() else {}
    peak = max(run.sampled_peak, usage.ru_maxrss, output.get("peak_rss_bytes", 0))
    if peak >= 4*GIB:
        watchdog = "memory"
    run.proc.returncode = os.waitstatus_to_exitcode(wait_status)
    status = {"memory": "MEMORY_CAP", "time": "TIME_CAP", "interrupted": "INTERRUPTED"}.get(watchdog)
    status = status or ("ERROR" if run.proc.returncode else output.get("status", "ERROR"))
    key_pin = None
    if job.mode == "prefix":
        key = output.pop("certificate", None)
        if key:
            assert replay(read(job.packet), key, "W4") == 9
            path = WORK / "pins" / f"CERT_{job.tag}-prefix.json"
            write(path, dict(certificate=key))
            key_pin = pin(path)
    output.pop("certificates", None)
    output.pop("witnesses", None)
    row = dict(status=status, phase=job.mode, job=job.label, cap_seconds=job.cap, watchdog=watchdog,
               started_utc=run.started_utc, elapsed_awake_seconds=awake()-run.elapsed_from,
               cpu_seconds=usage.ru_utime+usage.ru_stime, peak_rss_bytes=peak, exit_code=run.proc.returncode,
               reaped=True, launch_free_bytes=run.disk, second_launch_free_inactive_bytes=run.second_memory,
               packet=pin(job.packet), prefix_certificate=key_pin, log=pin(run.log),
               output=pin(job.output) if job.output.exists() else None, solver=output)
    checkpoint(f"RUN_{job.label}", **row)
    if status == "ERROR":
        print(run.log.read_text()[-2500:], flush=True)
    return row


def batch(jobs, deadline=None):
    """At most two search children and only one when free plus inactive is low."""
    deadline = END - CLOSEOUT if deadline is None else min(deadline, END - CLOSEOUT)
    queue, active, rows = deque(jobs), [], {}
    next_sample = 0
    try:
        while queue or active:
            while queue and len(active) < 2:
                second = None
                if active:
                    if awake() < next_sample:
                        break
                    second = memory_headroom()
                    next_sample = awake() + 10
                    if second < 10 * GIB:
                        break
                active.append(start_job(queue.popleft(), second, deadline))
            for run in active[:]:
                proc = run.proc
                pid, wait_status, usage = os.wait4(proc.pid, os.WNOHANG)
                watchdog = None
                if not pid:
                    run.sampled_peak = max(run.sampled_peak, resident(proc.pid))
                    if run.sampled_peak >= 4*GIB:
                        watchdog = "memory"
                    elif awake() >= run.elapsed_from + run.job.cap:
                        watchdog = "time"
                    if watchdog is None:
                        continue
                    proc.kill()
                    _, wait_status, usage = os.wait4(proc.pid, 0)
                active.remove(run)
                rows[run.job.label] = finish(run, wait_status, usage, watchdog)
            if active:
                sleep(.20)
    finally:
        for run in active:
            run.proc.kill()
            _, wait_status, usage = os.wait4(run.proc.pid, 0)
            finish(run, wait_status, usage, "interrupted")
    return rows


def input_path(tag):
    return WORK / "inputs" / f"{tag}.json"


def prefix_job(tag, budget):
    full = input_path(tag)
    packet = WORK / "inputs" / f"{tag}-prefix.json"
    write(packet, prefix_packet(read(full)))
    return Job(tag, "prefix", packet, budget)


def pool_job(tag, cap, key=None, hint=True):
    language = "fi" if "-fi-" in tag else "en"
    key = key or WORK / "pins" / f"CERT_{tag}-prefix.json"
    return Job(tag, "pool", input_path(tag), cap, key, ASSETS / f"S_{language}.bin" if hint else None)


def choose(job, run):
    """Run the unchanged C1 chooser on already verified W4 texts."""
    import pf1474_select as c1
    from cl1466_engine import load_case
    from lr1434_score import Model
    from sc1409_replay_io import text_hash

    set_environment()  # The original selector imports modules with legacy cache paths.
    raw = read(job.output) if run["output"] else {}
    assert not run["output"] or pin(job.output) == run["output"]
    packet = read(job.packet)
    case = load_case(job.packet)
    language = "fi" if "-fi-" in job.tag else "en"
    c1.ASSETS = ASSETS
    case.lm, case.source_model = c1.paths(language)
    scorer, entries = None, []
    records = raw.get("certificates", [])
    assert len(records) <= K
    seen = set()
    for record in records:
        key = record["certificate"]
        assert replay(packet, key, "W4") == 9
        assert record["rank"] == len(seen) + 1
        flat = bytes(x for body in key["plaintext"] for x in body)
        assert len(flat) == 1027 and flat not in seen
        seen.add(flat)
        if record["seconds"] > job.cap or record["peak_rss_bytes"] >= 4*GIB:
            continue
        if scorer is None:
            scorer = Model(case)
        text = key["plaintext"]
        entries.append(dict(rank=record["rank"], flat=flat, witness=key, text_sha256=text_hash(text),
                            old4=scorer.score(text, 4), S=scorer.score(text, 5)))
    pool = c1.Pool(job.packet, case, entries, {})
    ordered = c1.ranked(pool)
    pick, rule = c1.choose_c1(pool, ordered)
    scores = [{field: row[field] for field in ("rank", "text_sha256", "old4", "S", "worst")}
              | {"language_rank": i} for i, row in enumerate(ordered, 1)]
    row = dict(rule=rule, pick_rank=pick["rank"] if pick else None, pool_size=len(entries),
               preserved_certificates=len(records), closed=run["status"] == "UNSAT" and len(entries) == len(records),
               readable_count=sum(row["old4"] >= FLOOR for row in entries),
               c1_proposal_only=DOSSIER["c1"]["proposal_only"], scores=scores)
    return checkpoint(f"SEAL_{job.label}", status="SEALED", run=pin(OUT / f"RUN_{job.label}.json"),
                      pool=run["output"], **row)


def grade(job, seal):
    """Open the evaluator file only after the search and C1 decision are sealed."""
    assert read(OUT / f"SEAL_{job.label}.json") == seal
    packet = read(job.packet)
    if "shuffle" in job.tag:
        return checkpoint(f"GRADE_{job.label}", status="SILENT" if not seal["pool_size"] else "NONEMPTY",
                          null=True, pool_size=seal["pool_size"], closed=seal["closed"],
                          rule=seal["rule"], pick_rank=seal["pick_rank"])
    stem = job.tag.rsplit("-", 1)[0]
    if stem.startswith("dev-"):
        language = stem.split("-")[-1].upper()
        label = f"W4-29-{language}dev-floor"
        reference = OPEN / f"{label}.answer.json"
        expected = read(RELEASE / "STAGE1.json")["answers"][label]
        answer_path = WORK / "answers" / f"{stem}.json"
        checked_copy(reference, answer_path, expected)
    else:
        assert stem == "1577-en"
        reference = RETAINED / "pins/CERT_W4-en-full.json"
        answer_path = WORK / "answers/1577-en.json"
        expected = next(row["local"] for row in read(PREV / "STAGE0.json")["copied"]
                        if row["local"]["path"] == str(reference.relative_to(ROOT)))
        checked_copy(reference, answer_path, expected)
    answer = read(answer_path)
    assert replay(packet, answer, "W4") == 9
    ranks = {row["rank"]: row for row in seal["scores"]}
    candidates = []
    raw = read(job.output) if seal["pool"] else {}
    assert not seal["pool"] or pin(job.output) == seal["pool"]
    for entry in raw.get("certificates", []):
        rank = entry["rank"]
        if rank not in ranks:
            continue
        key = entry["certificate"]
        assert replay(packet, key, "W4") == 9
        changed = [[m, t, x, y] for m, (line, truth, crib) in enumerate(
            zip(key["plaintext"], answer["plaintext"], packet["crib"], strict=True), 1)
            for t, (x, y, known) in enumerate(zip(line, truth, crib, strict=True), 1)
            if x != y and known is None]
        assert all(packet["crib"][m-1][t-1] is None for m, t, _, _ in changed)
        candidates.append(dict(rank=rank, language_rank=ranks[rank]["language_rank"],
                               correct=1027-len(changed), residuals=changed, exact_messages=9))
    picked = next((row for row in candidates if row["rank"] == seal["pick_rank"]), None)
    return checkpoint(f"GRADE_{job.label}", status="GRADED", evaluator=pin(answer_path),
                      pool_size=seal["pool_size"], closed=seal["closed"], rule=seal["rule"],
                      candidates=candidates, exact_ranks=[row["rank"] for row in candidates if row["correct"] == 1027],
                      within_20_ranks=[row["rank"] for row in candidates if row["correct"] >= MINIMUM],
                      pick=picked, qualifies=bool(picked and picked["correct"] >= MINIMUM
                                                  and not seal["c1_proposal_only"]))


def run_pools(jobs, deadline=None):
    runs = batch(jobs, deadline)
    seals = {job.label: choose(job, runs[job.label]) for job in jobs}
    return {job.label: dict(run=runs[job.label], seal=seals[job.label],
                            grade=grade(job, seals[job.label])) for job in jobs}


def forced(pilot):
    run = pilot["dev-en-899-pool"]
    packet = read(input_path("dev-en-899"))
    prior_keys = [read(WORK / "pins" / f"CERT_dev-en-899-{mode}.json")["certificate"]
                  for mode in ("completion", "second")]
    if run["seal"]["pool"]:
        prior_keys.extend(row["certificate"] for row in read(ROOT / run["seal"]["pool"]["path"])["certificates"])
    control = pilot.get("dev-en-899-pool-plain")
    if control and control["seal"]["pool"]:
        prior_keys.extend(row["certificate"] for row in read(ROOT / control["seal"]["pool"]["path"])["certificates"])
    unique = {}
    for key in prior_keys:
        assert replay(packet, key, "W4") == 9
        unique.setdefault(tuple(map(tuple, key["plaintext"])), key)
    references = WORK / "inputs/dev-en-899-forced-references.json"
    write(references, list(unique.values()))
    checkpoint("FORCED_START", status="RUNNING", references=pin(references), distinct=len(unique))
    job = Job("dev-en-899", "forced", input_path("dev-en-899"),
              max(0, END - CLOSEOUT - awake() - 3), references)
    if job.cap < 120:
        return checkpoint("FORCED", status="TIME_LIMIT", reason="120 seconds plus closeout unavailable")
    row = batch([job])[job.label]
    return checkpoint("FORCED", status=row["status"], known_completions=len(unique),
                      forced=len(row["solver"].get("forced", ())),
                      ambiguous=len(row["solver"].get("ambiguous", ())),
                      unresolved=len(row["solver"].get("unresolved", ())),
                      witnesses=len(read(job.output)["witnesses"]) if row["output"] else 0,
                      run=pin(OUT / f"RUN_{job.label}.json"))


def ladder():
    checkpoint("STAGE3_START", status="RUNNING", rungs=list(RUNGS[1:]))
    low = None
    rungs = {}
    wall = None
    for rung in RUNGS[1:]:
        # Allow the sequential worst case for both plants plus the required null.
        if END - awake() - CLOSEOUT < 2*(PREFIX_CAP+POOL_CAP)+FULL_NULL_CAP+20:
            rungs[str(rung)] = dict(status="TIME_LIMIT", reason="two full plant budgets and required null unavailable")
            break
        checkpoint(f"RUNG_{rung}_START", status="RUNNING")
        tags = [f"dev-{language}-{rung}" for language in ("en", "fi")]
        a = batch([prefix_job(tag, PREFIX_CAP) for tag in tags])
        jobs = [pool_job(tag, POOL_CAP) for tag in tags if a[tag + "-prefix"]["status"] == "SAT"]
        b = run_pools(jobs)
        good = [tag for tag in tags if b.get(tag + "-pool", {}).get("grade", {}).get("qualifies")]
        prefixed = [row["status"] for row in a.values()]
        reason = "QUALIFIES" if good else "POOL-PREFIX-WALL" if all(x.endswith("_CAP") for x in prefixed) else "NO_QUALIFIER"
        rungs[str(rung)] = checkpoint(f"RUNG_{rung}", status=reason, prefix=a, pools=b, qualifiers=good)
        if not good:
            if reason == "POOL-PREFIX-WALL":
                wall = rung
            break
        low = rung, good[0]

    null, fi, alarm = None, None, False
    if low:
        rung, tag = low
        control = tag.replace(f"-{rung}", f"-shuffle-{rung}")
        checkpoint("LOWEST_NULL_START", status="RUNNING", tag=control, total_cap=FULL_NULL_CAP)
        source = prefix_job(control, FULL_NULL_CAP)
        start = awake()
        a = batch([source])[source.label]
        cap = FULL_NULL_CAP - (awake()-start) - .25
        b = None
        if a["status"] == "SAT" and cap > 0:
            job = pool_job(control, cap)
            b = run_pools([job])[job.label]
            alarm = b["seal"]["pick_rank"] is not None
        null = checkpoint("LOWEST_NULL", status="SOUNDNESS_ALARM" if alarm else "DONE",
                          tag=control, prefix=a, pool=b, combined_awake_seconds=awake()-start)
    if not alarm and END - awake() - CLOSEOUT >= FI_CAP + 10:
        checkpoint("FINNISH_START", status="RUNNING", cap=FI_CAP)
        job = prefix_job("1577-fi-899", FI_CAP)
        fi = batch([job])[job.label]
        checkpoint("FINNISH", status=fi["status"], run=pin(OUT / f"RUN_{job.label}.json"))
    elif not alarm:
        checkpoint("FINNISH", status="DROPPED", reason="1,800 seconds plus closeout unavailable")
    return checkpoint("STAGE3", status="SOUNDNESS_ALARM" if alarm else "DONE",
                      lowest=low, prefix_wall=wall, rungs=rungs, null=null, optional_finnish=fi)


def retained_files():
    removed, kept, total = [], [], 0
    for path in sorted(WORK.rglob("*")):
        if not path.is_file():
            continue
        size = path.stat().st_size
        if size > GIB and path.relative_to(WORK).parts[0] in {"tmp", "cache"}:
            path.unlink()
            removed.append(dict(path=str(path.relative_to(ROOT)), bytes=size))
        else:
            kept.append(pin(path))
            total += size
    return dict(bytes=total, files=kept, large_scratch_removed=removed)


def main():
    set_environment()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    assert read(OUT / "STAGE1.json")["status"] == "FROZEN"
    plan = OUT / "PLAN.md"
    origin = subprocess.check_output(["git", "show", f"origin/main:{plan.relative_to(ROOT)}"])
    assert plan.read_bytes() == origin
    before = checkpoint("STAGE2_START", status="RUNNING", pilot_target_seconds=PILOT_LIMIT)
    origin = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    jobs = [pool_job(PILOT[0], POOL_CAP), pool_job(PILOT[2], PILOT_NULL_CAP)]
    if END - CLOSEOUT - awake() >= 2*POOL_CAP+PILOT_NULL_CAP+900:
        jobs.append(pool_job(PILOT[1], POOL_CAP))
        if END - CLOSEOUT - awake() >= 3*POOL_CAP+PILOT_NULL_CAP+900:
            jobs.append(pool_job(PILOT[0], POOL_CAP, hint=False))
    pilot = run_pools(jobs)
    en = pilot["dev-en-899-pool"]["grade"]
    alarm = pilot["dev-fi-shuffle-899-pool"]["seal"]["pool_size"] != 0
    advance = (en["qualifies"] or bool(en["exact_ranks"])) and not alarm
    elapsed = awake() - START["start_awake"] - before["awake_seconds"]
    checkpoint("STAGE2", status="SOUNDNESS_ALARM" if alarm else "ADVANCE" if advance else "POOL-MISS-899",
                        freeze_origin=origin, pilot=pilot, retained_phase_a=DOSSIER["retained_prefix_runs"],
                        elapsed_since_stage_start=elapsed, dropped=[tag for tag in
                                     ("1577-en-899-pool", "dev-en-899-pool-plain") if tag not in pilot])
    stage3, followup = None, None
    if advance:
        stage3 = ladder()
    elif not alarm:
        checkpoint("STAGE3", status="SKIPPED", reason="Development English missed the 899 admission rule")
        followup = forced(pilot)
    else:
        checkpoint("STAGE3", status="SKIPPED", reason="Pilot shuffle soundness alarm")
    if stage3 and stage3["lowest"]:
        verdict = f"POOL-READS-{stage3['lowest'][0]}"
    elif stage3 and stage3["prefix_wall"]:
        verdict = "POOL-PREFIX-WALL"
    elif advance:
        some_pick_qualified = any(row["grade"].get("qualifies") for row in pilot.values())
        verdict = "POOL-READS-899" if some_pick_qualified else "POOL-MISS-899"
    else:
        verdict = "POOL-MISS-899"
    records = [read(path) for path in sorted(OUT.glob("RUN_*.json"))]
    parent = resource.getrusage(resource.RUSAGE_SELF)
    checkpoint("RESULT", status="SOUNDNESS_ALARM" if alarm or (stage3 and stage3["status"] == "SOUNDNESS_ALARM") else "DONE",
               verdict=verdict, stage2=pin(OUT / "STAGE2.json"), stage3=pin(OUT / "STAGE3.json"),
               forced=pin(OUT / "FORCED.json") if followup else None,
               child_cpu_seconds=sum(row["cpu_seconds"] for row in records),
               child_awake_seconds=sum(row["elapsed_awake_seconds"] for row in records),
               parent_cpu_seconds=parent.ru_utime+parent.ru_stime,
               largest_child_peak_rss_bytes=max(row["peak_rss_bytes"] for row in records),
               all_children_reaped=all(row["reaped"] for row in records),
               children=len(records), retention=retained_files())


def interrupt(signum, _frame):
    raise InterruptedError(f"Received {signum}")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGINT, interrupt)
    main()
