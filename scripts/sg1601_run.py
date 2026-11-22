"""Coordinate the frozen W4 practice searches without accessing the answers."""

import asyncio
from importlib.metadata import version
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys

from cf1583_pins import cuts_of
from cf1583_worker import prefix_packet
import cs1590_run as chooser
from cs1590_run import Trial
from fm1577_common import GIB, PYTHON, awake, read, replay, utc, write
import gp1581_runtime as resources
from gp1581_runtime import pin, same_bytes
from sg1601_crib_export import CUTS, LENGTHS, OUT, ROOT, ROOTS, WORK
import sf1593_runtime
import sf1593_screen as frozen
from wd1579_run import resident

ORDER = [root + suffix for root in ROOTS for suffix in ("", "-shuffle")]
BUDGET = 900
RESERVE = 240
OLD = ROOT / "generated/sg1599"
ASSETS = ROOT / "generated/sf1593/assets"
CHILDREN = set()


def deadline():
    return read(OUT / "START.json")["deadline_awake"]


def checkpoint(name, **data):
    now = awake()
    row = dict(utc=utc(), elapsed_awake_s=round(14400 + now - deadline(), 3),
               remaining_awake_s=round(deadline() - now, 3), **data)
    write(OUT / f"{name}.json", row)
    return row


def prepare():
    os.umask(0o077)
    resources.WORK = WORK
    for name in ("inputs", "outputs", "pins", "selections", "logs", "tmp", "cache"):
        (WORK / name).mkdir(exist_ok=True)
    (WORK / "assets").symlink_to(ASSETS, target_is_directory=True)
    resources.setup()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    public = read(OUT / "STAGE0.json")
    assert public["status"] == "PASS"
    plan = ROOT / "results/steerfour29_1593_20261122/STAGE1.json"
    expected = read(plan)
    assert expected["remedy"] == "R-restart"
    versions = expected["versions"]
    assert version("numpy") == versions["numpy"] and version("python-sat") == versions["sat"]
    assert sys.version == versions["python"]
    score_pins = [spec for spec in expected["pins"] if (ROOT / spec["path"]).parent == ASSETS]
    assert len(score_pins) == 4
    extras = read(ROOT / "results/cribpool29_1589_20261122/STAGE0.json")["c1"]
    specs = [expected["plan"], *expected["source"], versions["native"], *score_pins,
             *extras["code"], extras["guards"], extras["freeze"]]
    for spec in specs:
        assert same_bytes(pin(ROOT / spec["path"]), spec), spec["path"]
    phase_a, phase_b = "cf1583_worker.py", "sf1593_worker.py"
    checkpoint("PIPELINE", source_manifest=pin(plan), checked_pins=len(specs), scores=score_pins,
               phase_a=pin(ROOT / "scripts" / phase_a), phase_b=pin(ROOT / "scripts" / phase_b),
               chooser=pin(ROOT / "scripts/cs1590_run.py"), guards=extras["guards"],
               stats_observer=pin(ROOT / "scripts/sg1601_prefix_stats.py"))

    # Rebind only paths and receipt placement for the frozen command and C1.
    sf1593_runtime.WORK = WORK
    frozen.input_path = chooser.input_path = lambda tag: WORK / "inputs" / f"{tag}.json"
    frozen.table = lambda language: ASSETS / f"S_{language}.bin"
    chooser.WORK, chooser.OUT, chooser.checkpoint = WORK, OUT, checkpoint


def solver_input(cell):
    public = OLD / f"{cell}.json"
    spec = read(OUT / "STAGE0.json")["packet_copies"][cell]
    assert pin(public) == spec
    packet = read(public)
    crib_path = WORK / f"cribs/{cell}.json"
    assert pin(crib_path)["sha256"] == read(OUT / "CRIBS.json")["sha256"][cell]
    crib = read(crib_path)["crib"]
    assert cuts_of(crib) == list(CUTS) and tuple(map(len, crib)) == LENGTHS
    assert packet["id"] == cell and packet["copy_ties"] == [] and packet["reader_condition"] == "floor"
    language = cell.split("-")[2][:2].lower()
    assert language in ("en", "fi")
    tag = f"practice-{language}-{cell}-960"
    payload = {field: packet[field] for field in ("n", "a", "sites", "ciphertext")}
    payload.update(crib=crib, names=[], moves=[], lm=str(ASSETS / f"lm_{language}.bin"),
                   source_model=str(ASSETS / f"S_{language}.bin"))
    path = frozen.input_path(tag)
    assert not path.exists()
    write(path, payload)
    return tag, language, path, payload


async def admission(end):
    while awake() < end:
        state = resources.resources()
        if state["disk_free_bytes"] < 6 * GIB:
            raise OSError("Under 6 GiB free disk")
        if not CHILDREN or (len(CHILDREN) < 2 and state["free_plus_inactive_bytes"] >= 10 * GIB):
            return state
        await asyncio.sleep(2)
    return None


def reap(proc, force):
    if force:
        try:
            proc.kill()
        except ProcessLookupError:
            pass
    _, state, usage = os.wait4(proc.pid, 0)
    proc.returncode = os.waitstatus_to_exitcode(state)
    return usage


async def timed(label, phase, end, command, *, start=None, batch=None, alloc=False):
    # Admission may wait for the other owned child. Include any such wait in
    # the phase cap, and give the restart worker its original slice at launch.
    at_launch = await admission(end)
    output = WORK / "outputs" / f"{label}.json"
    if at_launch is None:
        raw = read(output) if output.exists() else {}
        return dict(status="TIME_CAP", cpu_seconds=0, peak_rss_bytes=0,
                    output=pin(output) if output.exists() else None, launch_wait=True), raw
    began, wall = awake(), utc()
    stop = min(end, began + frozen.BATCH_SECONDS + 6) if batch is not None else end
    suffix = f"-b{batch:02d}" if batch is not None else ""
    log = WORK / "logs" / f"{label}{suffix}.log"
    script, *args = command(output, began if start is None else start, stop, began)
    with log.open("x") as stream:
        proc = subprocess.Popen([str(PYTHON), "-B", str(ROOT / "scripts" / script), *map(str, args)],
                                stdout=stream, stderr=subprocess.STDOUT,
                                env=sf1593_runtime.environment(alloc))
    CHILDREN.add(proc)
    print(f"{wall} launch {label}{suffix}, {stop - began:.1f}s", flush=True)
    usage, watchdog, peak = None, None, 0
    samples, next_sample = [], began
    try:
        while usage is None:
            pid, state, finished = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                proc.returncode = os.waitstatus_to_exitcode(state)
                usage = finished
                break
            now, rss = awake(), resident(proc.pid)
            peak = max(peak, rss)
            if now >= next_sample:
                samples.append([round(now - began, 3), rss])
                next_sample = now + 5
            if rss >= 4 * GIB or now >= stop:
                watchdog = "MEMORY_CAP" if rss >= 4 * GIB else "TIME_CAP"
                samples.append([round(now - began, 3), rss])
                usage = reap(proc, True)
                break
            await asyncio.sleep(.25)
    finally:
        if usage is None:
            reap(proc, True)
        CHILDREN.remove(proc)
    peak = max(peak, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    status = ("MEMORY_CAP" if peak >= 4 * GIB else watchdog or
              ("ERROR" if proc.returncode else raw.get("status", "ERROR")))
    if batch is not None and raw.get("status") == "ERROR":
        status = "ERROR"
    receipt = dict(status=status, phase=phase, started_utc=wall,
                   elapsed_awake_seconds=round(awake() - began, 3),
                   cpu_seconds=usage.ru_utime + usage.ru_stime, peak_rss_bytes=peak,
                   reaped=True, exit_code=proc.returncode, watchdog=watchdog, resources=at_launch,
                   rss_samples=samples, log=pin(log),
                   output=pin(output) if output.exists() else None)
    write(WORK / "logs" / f"{label}{suffix}-receipt.json", receipt)
    return receipt, raw


async def prefix(tag, cell, packet):
    path = WORK / "inputs" / f"{tag}-prefix.json"
    truncated = prefix_packet(packet)
    write(path, truncated)
    observed = cell.startswith("W4-29-FI") and not cell.endswith("-shuffle")
    script = "sg1601_prefix_stats.py" if observed else "cf1583_worker.py"
    end = awake() + BUDGET
    trial, raw = await timed(f"{tag}-prefix", "A", end, lambda output, _, stop, __: (
        script, "prefix", path, output, stop, "-"), alloc=True)
    metrics = {name: raw.get(name) for name in ("sat", "initial_cnf", "current_cnf", "build_seconds",
                                                "elapsed_seconds", "refinement_rounds")}
    prior = None
    key = raw.get("certificate") if trial["status"] == "SAT" else None
    if key is not None:
        assert replay(truncated, key, "W4") == 9
        prior = WORK / "pins" / f"{cell}-prefix.json"
        write(prior, {"certificate": key})
    row = dict(trial, cap_seconds=BUDGET, statistics=metrics,
               replayed_messages=9 if prior else 0, key=pin(prior) if prior else None)
    checkpoint(f"A_{cell}", **row)
    return row, prior


async def suffix(trial):
    began = awake()
    end = began + trial.budget
    rows, raw = [], {}
    while awake() < end - .7:
        def command(output, zero, stop, launched):
            call = frozen.steer_command(trial.tag, trial.language, trial.prior, None, (),
                                        batch_end=launched + frozen.BATCH_SECONDS, trial_end=end)
            return call(output, zero, stop)

        row, raw = await timed(trial.label, "B", end, command, start=began, batch=len(rows) + 1)
        rows.append(row)
        status = row["status"]
        if status in ("ERROR", "MEMORY_CAP", "ROUND_CAP", "OPTIMAL", "UNSAT") or awake() >= end - .7:
            break
        if status == "TIME_CAP" and not raw.get("state"):
            # The original restart driver cannot resume without an atomic state.
            status = "ERROR"
            break
        assert status in ("BATCH", "TIME_CAP"), status
    if status in ("BATCH", "ROUND_CAP"):
        status = "TIME_CAP"
    final = dict(status=status, cap_seconds=trial.budget, elapsed_awake_seconds=round(awake() - began, 3),
                 cpu_seconds=sum(row["cpu_seconds"] for row in rows),
                 peak_rss_bytes=max(row["peak_rss_bytes"] for row in rows),
                 output=rows[-1]["output"], child_count=len(rows), legal_texts_found=raw.get("legal_texts_found", 0),
                 frontier=raw.get("frontier"), lower=raw.get("lower"), upper=raw.get("upper"),
                 batches=[{key: value for key, value in row.items()
                           if key in {"status", "cpu_seconds", "peak_rss_bytes", "elapsed_awake_seconds", "reaped"}}
                          for row in rows])
    checkpoint(f"RUN_{trial.label}", **final)
    return final, raw


async def run_cell(cell):
    tag, language, path, packet = solver_input(cell)
    a, prior = await prefix(tag, cell, packet)
    if a["status"] == "ERROR":
        raise RuntimeError("Phase A launch or solver error")
    trial = Trial(tag, language, BUDGET, prior)
    b, raw = await suffix(trial)
    pick = chooser.choose(trial, b)
    selected = None
    if cell.endswith("-shuffle"):
        candidates = raw.get("certificates", ())
        if candidates:
            selected = min(enumerate(candidates), key=lambda pair: (pair[1]["seconds"], pair[0]))[1]["certificate"]
            assert replay(packet, selected, "W4") == 9
    elif pick["pick"]:
        selected = read(ROOT / pick["pick"]["path"])
    output = None
    if selected is not None:
        assert replay(packet, selected, "W4") == 9
        path = WORK / "selections" / f"{cell}.json"
        write(path, {"certificate": selected})
        output = pin(path)
    status = "SAT" if output else b["status"]
    if not output and status == "OPTIMAL":
        status = "TIME_CAP"
    row = checkpoint(f"CELL_{cell}", status=status, output=output, prefix=a, suffix=b,
                     cell=cell, language=language, c1=pick["rule"], c1_readable=pick["readable"],
                     c1_count=pick["count"], c1_pick_rank=pick["pick_rank"],
                     cpu_seconds=a["cpu_seconds"] + b["cpu_seconds"],
                     awake_seconds=a.get("elapsed_awake_seconds", 0) + b["elapsed_awake_seconds"],
                     peak_rss_bytes=max(a["peak_rss_bytes"], b["peak_rss_bytes"]))
    print(f"{utc()} done {cell}: {status}, A {a['status']}, B {b['status']}, C1 {pick['rule']}", flush=True)
    return row


async def panel():
    active, receipts = {}, {}
    next_cell = 0
    while active or next_cell < len(ORDER):
        for cell, task in list(active.items()):
            if task.done():
                try:
                    receipts[cell] = task.result()
                except Exception as exc:
                    receipts[cell] = checkpoint(f"CELL_{cell}", status="ERROR", output=None, cell=cell,
                                                error=str(exc))
                del active[cell]
        if next_cell < len(ORDER) and len(active) < 2:
            state = resources.resources()
            if awake() + 2 * BUDGET + RESERVE > deadline() or state["disk_free_bytes"] < 6 * GIB:
                reason = ("full budget would exceed the hard deadline" if awake() + 2 * BUDGET + RESERVE > deadline()
                          else "under 6 GiB free disk")
                for cell in ORDER[next_cell:]:
                    receipts[cell] = checkpoint(f"CELL_{cell}", status="SKIPPED", output=None,
                                                cell=cell, reason=reason)
                next_cell = len(ORDER)
            elif not active or state["free_plus_inactive_bytes"] >= 10 * GIB:
                cell = ORDER[next_cell]
                active[cell] = asyncio.create_task(run_cell(cell))
                next_cell += 1
        if active:
            await asyncio.sleep(.5)
    return receipts


def seal(receipts):
    plan = read(OUT / "STAGE0.json")["plans"]["1581"]
    write(OUT / "SEAL.json", dict(plan_sha256=plan["sha256"], addendum_sha256=pin(OUT / "PLAN.md")["sha256"],
                                known=sum(CUTS), outputs={cell: receipts[cell]["output"] for cell in ORDER},
                                statuses={cell: receipts[cell]["status"] for cell in ORDER}))
    checkpoint("STAGE2", status="SEALED", seal=pin(OUT / "SEAL.json"),
               cells={cell: pin(OUT / f"CELL_{cell}.json") for cell in ORDER})


if __name__ == "__main__":
    assert not (OUT / "STAGE2_START.json").exists(), "One frozen run only"
    assert awake() < deadline()
    prepare()
    checkpoint("STAGE2_START", status="RUNNING", order=ORDER, resources=resources.resources())
    signal.signal(signal.SIGTERM, lambda *_: signal.raise_signal(signal.SIGINT))
    seal(asyncio.run(panel()))
