"""Freeze and run the scaled Separator pilot and gated ladder on macOS."""

from collections import deque
import ctypes
import importlib.util
from math import ceil, exp, inf, isfinite, log
import os
from pathlib import Path
import resource
import shutil
import signal
from statistics import linear_regression, median
import sys
from time import process_time, sleep

import pysat
import pysolvers

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from jx2032_model import (CO_PROTOCOL, DIAGNOSTIC, GEOMETRY, RUNGS, encrypt, equivalence, frame, inverse,
                         practice, reencrypt, shuffle, source_specs, width)
from jx2032_v1 import BACKEND, CONFLICT_SLICE, Formula, search

OUT = ROOT / "results/jointscale_2032_20261128"
GEN = OUT / "generated"
BUILD, PACKETS, ANSWERS, RUNS = (GEN / name for name in ("build", "packets", "answers", "runs"))
ARCHIVE = ROOT / "results/lazysat_2026_20261128"
AWAKE_CAP, RESERVE = 12600, 240
PILOT_CAP, LADDER_CAP = 600, 900
WORKERS, MEMORY_MIB = 2, 5120
LIBC = ctypes.CDLL(None)
PATHS = ("jx2032_run.py", "jx2032_model.py", "jx2032_v1.py", "jx2032_oracle.py",
         "ls2026_v1.py", "ft1578_runtime.py", "wb2008_model.py", "wd2007_model.py",
         "wj1969_windows.py", "fs1883_geometry.py", "jp1746_model.py", "cz1759_sources.py")


def start():
    for path in (BUILD, PACKETS, ANSWERS, RUNS):
        path.mkdir(parents=True, exist_ok=True)
    initial = OUT / "START.json"
    if not initial.exists():
        py = GEN / "start.txt"
        now, clock, _ = py.read_text().split() if py.exists() else (utc(), awake(), sys.executable)
        write(initial, dict(start_utc=now, start_awake=float(clock), cap_awake_s=AWAKE_CAP,
                            worker_limit=WORKERS, worker_hard_memory_bytes=MEMORY_MIB*2**20,
                            initial_free_bytes=free_disk()))


def end():
    return read(OUT / "START.json")["start_awake"] + AWAKE_CAP - RESERVE


def check():
    if awake() >= end():
        raise TimeoutError("Measured awake deadline, less the closeout reserve")
    return awake()


def mark(name, **data):
    row = dict(utc=utc(), awake_s=round(awake()-read(OUT/"START.json")["start_awake"],3),
               **data)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def archived():
    record = read(ARCHIVE / "FREEZE.json")
    native = verify(record["backend_module"], Path(pysolvers.__file__))
    historical = BUILD / "ls2026"
    historical.mkdir(exist_ok=True)
    rebuilt = []
    for spec in record["sources"]:
        source = ROOT / spec["path"]
        verify(spec, source)
        copy = historical / source.name
        shutil.copyfile(source, copy)
        rebuilt.append(verify(spec, copy))
    for spec in record["build"]:
        verify(spec, historical / Path(spec["path"]).name)
    loader = importlib.util.spec_from_file_location("archived_ls2026", historical/"ls2026_v1.py")
    rebuilt_solver = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(rebuilt_solver)
    spec = read(ARCHIVE/"STAGE0_INTAKE.json")["inputs"]["en2"]
    for field in ("packet","answer"):
        verify(spec[field])
    packet, answer = (read(ROOT / spec[field]["path"]) for field in ("packet","answer"))
    n = len(answer["q"])
    offset = answer["sites"][-1]
    deck = answer["q"][offset:] + answer["q"][:offset]
    row = [(answer["separator_row"][(p+offset)%n]-offset)%n for p in range(n)]
    sites = [(p-offset)%n for p in answer["sites"]]
    traced, failure = rebuilt_solver.replay(packet, inverse(deck), inverse(row), len(sites))
    assert failure is None and traced[0] == [[sites[x] for x in body] for body in answer["plaintext"]]
    return dict(tag="en2", cells=sum(map(len,packet["ciphertext"])), messages=len(packet["ciphertext"]),
                sources=rebuilt, backend=native, packet=spec["packet"], answer=spec["answer"])


def stage0():
    from pysat.solvers import Solver
    from jx2032_oracle import audit
    check()
    mark("STAGE0_START", status="running", free_bytes=free_disk())
    rebuilt = archived()
    mark("STAGE0_ARCHIVE", status="pass", **rebuilt)
    rounds = []
    for band,n in enumerate((DIAGNOSTIC,*RUNGS)):
        for language in ("en", "fi"):
            check()
            label = f"stage0-{n}-{language}"
            packet, truth, source = practice(n,label,language,0,band,check)
            assert reencrypt(packet,truth) == truth["plaintext"]
            with Solver(name=BACKEND) as solver:
                formula = Formula(solver,packet,(width(n),))
                traces = [[truth["sites"][x] for x in row] for row in truth["plaintext"]]
                projected = formula.projection(inverse(truth["row"]),inverse(truth["deck"]),traces)
                sites = set(truth["sites"])
                assert solver.solve(assumptions=[
                    *projected, *(lit if p in sites else -lit for p,lit in enumerate(formula.bank))])
                p,d,c = formula.values(solver.get_model())
                assert not list(formula.links(p,d,c))
            p_path, a_path = store_sheet(label,packet,truth)
            rounds.append(dict(label=label, n=n, language=language, source=source,
                               packet=pin(p_path), evaluator=pin(a_path)))
    mark("STAGE0_ROUNDTRIPS", status="pass", sheets=rounds)
    checks = audit(check)
    mark("STAGE0", status="pass", frames=[frame(n) for n in (DIAGNOSTIC,*RUNGS)], toy=checks,
         enumeration_pairs=sum(row["reset_move_pairs"] for row in checks),
         named_key_count=sum(row["legal_named_keys"] for row in checks),
         checked_clauses=sum(row["learn_clauses"] for row in checks),
         round_trip_sheets=len(rounds))


def plan():
    data = {}
    data["pilot"] = [dict(n=31,name=f"pilot-31-{language}",language=language,band=0,shuffle=True)
                     for language in ("en","fi")]
    data["diagnostic"] = [dict(n=DIAGNOSTIC,name=f"diagnostic-{DIAGNOSTIC}-en",
                               language="en",band=1,shuffle=False)]
    for rung,n in enumerate(RUNGS):
        data[f"rung-{n}"] = [dict(n=n,name=f"rung-{n}-{lang}{j+1}",language=lang,
                                  band=2+2*rung+j,shuffle=j==0)
                             for j in range(2) for lang in ("en","fi")]
    return data


def freeze():
    check()
    assert read(OUT/"STAGE0.json")["status"] == "pass"
    assert not (OUT/"FREEZE.json").exists()
    new = BUILD / "jx2032"
    new.mkdir(exist_ok=True)
    sources = []
    for path in PATHS:
        source, target = ROOT/"scripts"/path, new/path
        shutil.copyfile(source,target)
        sources.append(dict(source=pin(source), frozen=pin(target)))
    mark("FREEZE", status="frozen", solver="jx2032-v1", backend=BACKEND,
         backend_version=pysat.__version__, backend_module=pin(Path(pysolvers.__file__)),
         python=sys.version, sources=sources, count_reference="steps 1893/1895 and 1993",
         conflicts_per_slice=CONFLICT_SLICE, geometry=pin(GEOMETRY),
         source_archive_protocol=pin(CO_PROTOCOL), sources_spec=source_specs(),
         input_fields=["ciphertext","deck size","reader count","move size","max word length",
                       "reader separation policy"],
         reader_policy="27 distinct sites; retain the archived universal no-double bank law when n >= 54",
         fit_rule="First legal exact nine-body re-encryption. Exact key or same full text under "
                  "one bijective name assignment qualifies as recovery. Distinct-text fits counted separately.",
         pilot_rule="At least 1/2 recoveries and 0/2 legal control keys. If pilot fails, "
                    "try one 27-card diagnostic and stop.",
         ladder_rule="At least 3/4 recoveries at each rung; first miss stops. Controls reported separately.",
         diagnostic_rule="One English plant under the same 600 CPU s cap.",
         budgets=dict(pilot=PILOT_CAP,ladder=LADDER_CAP,diagnostic=PILOT_CAP,
                      stage3=LADDER_CAP, same_sheet_arms=["spaces","move","width-union"],
                      relative_sizes=list(range(-3,4))),
         extrapolation_rule="OLS log median against n and key bits on passing rungs. "
                            "Range is the envelope across both fits, observed residuals and leave-one-rung-out "
                            "fits if at least three rungs pass. At least two passing rungs required. "
                            "A censored median invalidates the projection. Two-worker conversion uses "
                            "the serial per-sheet range, since this backend takes one core per sheet.",
         plan=plan(), frames=[frame(n) for n in (DIAGNOSTIC,*RUNGS)])


def verify_build():
    freeze_record = read(OUT/"FREEZE.json")
    for row in freeze_record["sources"]:
        verify(row["frozen"])
    verify(freeze_record["backend_module"], Path(pysolvers.__file__))
    return freeze_record


def store_sheet(label,packet,truth=None):
    p = PACKETS/f"{label}.json"
    a = ANSWERS/f"{label}.json"
    write(p,packet)
    if truth is not None:
        write(a,truth)
    return p,a


def draw(phase, definitions):
    check()
    jobs, inputs = [], {}
    cap = LADDER_CAP if phase.startswith("rung-") else PILOT_CAP
    for definition in definitions:
        label, n, lang, band = (definition[k] for k in ("name", "n", "language", "band"))
        packet, truth, source = practice(n,label,lang,1,band,check)
        p, a = store_sheet(label,packet,truth)
        inputs[label] = dict(packet=pin(p),evaluator=pin(a),source=source,role="practice")
        jobs.append(dict(label=label,packet=str(p),widths=[width(n)],cap=cap,role="practice"))
        if definition["shuffle"]:
            target = label+"-shuffle"
            control, details = shuffle(packet,target)
            p, _ = store_sheet(target,control)
            inputs[target] = dict(packet=pin(p),source=details,parent=label,role="shuffle")
            jobs.append(dict(label=target,packet=str(p),widths=[width(n)],cap=cap,role="shuffle"))
    mark(phase.upper()+"_INPUTS",status="sealed inputs", inputs=inputs)
    return jobs


def check_spawn(error):
    if error:
        raise OSError(error, os.strerror(error))


def launch(job, log):
    """The kernel enforces active and inactive memory caps for owned workers."""
    check()
    free = free_disk()
    attr, actions = ctypes.c_void_p(), ctypes.c_void_p()
    check_spawn(LIBC.posix_spawnattr_init(ctypes.byref(attr)))
    try:
        check_spawn(LIBC.posix_spawn_file_actions_init(ctypes.byref(actions)))
        try:
            check_spawn(LIBC.posix_spawnattr_setjetsam_ext(
                ctypes.byref(attr), ctypes.c_short(0x04|0x08), -1, MEMORY_MIB, MEMORY_MIB))
            with (log/"worker.log").open("wb") as stream:
                for descriptor in (1,2):
                    check_spawn(LIBC.posix_spawn_file_actions_adddup2(
                        ctypes.byref(actions), stream.fileno(), descriptor))
                command = (sys.executable,"-B",BUILD/"jx2032/jx2032_run.py","worker",job)
                args = [os.fsencode(arg) for arg in command]
                env = [os.fsencode(f"{key}={value}") for key,value in os.environ.items()]
                argv = (ctypes.c_char_p*(len(args)+1))(*args)
                envp = (ctypes.c_char_p*(len(env)+1))(*env)
                pid = ctypes.c_int()
                check_spawn(LIBC.posix_spawn(ctypes.byref(pid),args[0],ctypes.byref(actions),
                                            ctypes.byref(attr),argv,envp))
            return pid.value,free
        finally:
            LIBC.posix_spawn_file_actions_destroy(ctypes.byref(actions))
    finally:
        LIBC.posix_spawnattr_destroy(ctypes.byref(attr))


def worker(job):
    maximum = ceil(job["cap"])
    resource.setrlimit(resource.RLIMIT_CPU,(maximum,maximum))
    start_cpu = process_time()
    output = Path(job["output"])
    packet = read(job["packet"])
    result = search(packet,job["widths"],job["cap"],job["deadline"],
                    lambda data:write(output,data),start_cpu)
    write(output,result)


def stop_owned(pid):
    try:
        os.kill(pid,signal.SIGTERM)
    except ProcessLookupError:
        pass


def run_jobs(jobs,deadline):
    waiting, running, completed = deque(jobs), {}, {}
    try:
        while waiting or running:
            while waiting and len(running)<WORKERS and awake()<deadline:
                job = waiting.popleft()
                label = job["label"]
                log = RUNS/label
                log.mkdir()
                output = log/"result.json"
                file = log/"job.json"
                write(file,job | dict(output=str(output),deadline=deadline))
                pid, free = launch(file,log)
                running[pid] = (job,output,free,awake())
            if not running:
                break
            any_done = False
            for pid, (job,output,free,launched) in list(running.items()):
                done, status, usage = os.wait4(pid,os.WNOHANG)
                if not done:
                    if awake() >= deadline:
                        stop_owned(pid)
                    continue
                any_done = True
                del running[pid]
                result = read(output) or {}
                code = os.waitstatus_to_exitcode(status)
                if code in (-signal.SIGTERM,-signal.SIGKILL,-signal.SIGXCPU):
                    result.update(status="cap",partial_statistics=True)
                elif code:
                    raise RuntimeError(f"{job['label']} exited {code}: {(output.parent/'worker.log').read_text()[-3000:]}")
                result.update(cpu_process_s=usage.ru_utime+usage.ru_stime, wall_s=awake()-launched,
                              peak_rss_bytes=usage.ru_maxrss,free_bytes_before=free,exit_code=code)
                write(output,result)
                completed[job["label"]] = result
                print(job["label"],result.get("status"),round(result["cpu_process_s"],3),flush=True)
            if not any_done:
                sleep(1)
    finally:
        for pid in running:
            stop_owned(pid)
        for pid in running:
            os.waitpid(pid,0)
    return completed


def evaluate(phase, jobs, completed):
    mark(phase.upper()+"_SEAL",status="sealed outputs before grading",
         outputs={job["label"]:pin(RUNS/job["label"]/"result.json")
                  for job in jobs if job["label"] in completed})
    rows = []
    for job in jobs:
        label = job["label"]
        packet = read(job["packet"])
        row = (completed.get(label) or dict(status="awake deadline")) | dict(
            label=label,role=job["role"],widths=job["widths"],n=packet["n"])
        witness = row.pop("witness",None)
        row.update(legal_key=False,exact_key=False,equivalent=False)
        if witness:
            assert row["status"] == "key"
            assert sum(x != y for x,y in enumerate(witness["row"])) in job["widths"]
            decoded = reencrypt(packet,witness)
            assert decoded is not None, label
            row.update(legal_key=True,replayed_cells=sum(map(len,decoded)),replayed_bodies=len(decoded))
            if job["role"] == "practice":
                truth = read(ANSWERS/f"{job.get('parent',label)}.json")
                naming = equivalence(decoded,truth["plaintext"],packet["readers"])
                row["equivalent"] = naming is not None
                row["exact_key"] = (all(witness[k] == truth[k] for k in ("deck", "row"))
                                    and set(witness["sites"]) == set(truth["sites"])
                                    and naming is not None
                                    and all(witness["sites"][x] == truth["sites"][y]
                                            for x,y in naming.items()))
                row["space_matches"] = sum((x == packet["readers"]-1) == (y == packet["readers"]-1)
                                           for a,b in zip(decoded,truth["plaintext"],strict=True)
                                           for x,y in zip(a,b,strict=True))
        rows.append(row)
    return rows


def summarize(rows):
    plants = [row for row in rows if row["role"] == "practice"]
    nulls = [row for row in rows if row["role"] == "shuffle"]
    observed = [row["cpu_process_s"] for row in plants if "cpu_process_s" in row]
    solved = [row["cpu_process_s"] if row["equivalent"] or row["exact_key"] else inf
              for row in plants]
    uncensored_median = median(solved) if solved else inf
    return dict(plants=len(plants), recovered=sum(isfinite(t) for t in solved),
                legal_plant_keys=sum(row["legal_key"] for row in plants),
                exact_keys=sum(row["exact_key"] for row in plants),
                nulls=len(nulls), null_keys=sum(row["legal_key"] for row in nulls),
                plant_cpu_median=median(observed) if observed else None,
                recovery_cpu_median=uncensored_median if isfinite(uncensored_median) else None,
                capped_plants=sum(row["status"]=="cap" for row in plants),
                capped_nulls=sum(row["status"]=="cap" for row in nulls),
                unsat_nulls=sum(row["status"]=="unsat" for row in nulls),
                all_completed=all("cpu_process_s" in row for row in rows))


def wave(phase, jobs, deadline):
    check()
    mark(phase.upper()+"_START",status="running",deadline_awake=deadline,jobs=len(jobs))
    rows = evaluate(phase,jobs,run_jobs(jobs,deadline))
    totals = summarize(rows)
    mark(phase.upper(),status="complete" if totals["all_completed"] else "incomplete",
         rows=rows,summary=totals)
    return totals


def stage1():
    frozen = verify_build()
    check()
    jobs = draw("pilot",frozen["plan"]["pilot"])
    total = wave("pilot",jobs,end())
    passed = total["all_completed"] and total["recovered"] >= 1 and total["null_keys"] == 0
    diag = None
    if not passed and awake()<end():
        diag = wave("diagnostic",draw("diagnostic",frozen["plan"]["diagnostic"]),end())
    mark("STAGE1",status="pass" if passed else "stop",pilot=total,diagnostic=diag)


def regression(passing):
    if len(passing)<2:
        return dict(status="unavailable",reason="fewer than two passing rungs")
    sizes = [n for n,_ in passing]
    if any(row["recovery_cpu_median"] is None for _,row in passing):
        return dict(status="unavailable", reason="passing rung median is censored")
    y = [log(row["recovery_cpu_median"]) for _,row in passing]
    models, envelope = {}, []
    for field, x in (("n",sizes),("key_bits",[frame(n)["key_bits"] for n in sizes])):
        at = 83 if field == "n" else frame(83)["key_bits"]
        slope, intercept = linear_regression(x,y)
        prediction = slope*at+intercept
        residual = max(abs(yi-(slope*xi+intercept)) for xi,yi in zip(x,y,strict=True))
        candidates = [prediction-residual,prediction+residual]
        if len(x)>2:
            for skip in range(len(x)):
                a,b = linear_regression(x[:skip]+x[skip+1:],y[:skip]+y[skip+1:])
                candidates.append(a*at+b)
        try:
            values = [exp(u) for u in candidates]
            models[field] = dict(slope=slope,intercept=intercept,prediction_cpu_s=exp(prediction),
                                 range_cpu_s=[min(values),max(values)])
        except OverflowError:
            return dict(status="unavailable",reason="projection overflow",passing_sizes=sizes)
        envelope.extend(values)
    return dict(status="fit",passing_sizes=sizes,models=models,
                range_cpu_s=[min(envelope),max(envelope)],
                range_serial_hours=[min(envelope)/3600,max(envelope)/3600])


def stage2():
    frozen = verify_build()
    check()
    if read(OUT/"STAGE1.json")["status"] != "pass":
        mark("STAGE2",status="gated",largest_passing_n=None,fit=regression([]))
        return
    results, passing = {}, []
    for n in RUNGS:
        # Preserve time for the declared per-case caps when the machine permits.
        if awake()>=end():
            break
        phase = f"rung-{n}"
        result = wave(phase,draw(phase,frozen["plan"][phase]),end())
        results[n] = result
        if result["recovered"]<3 or not result["all_completed"]:
            break
        passing.append((n,result))
    fit = regression(passing)
    mark("STAGE2",status="complete" if results else "awake deadline",rungs=results,
         largest_passing_n=passing[-1][0] if passing else None,fit=fit)
    if fit["status"]=="fit" and fit["range_serial_hours"][1]<=40:
        mark("LONGJOB_PROPOSAL",status="draft for planner",solver="jx2032-v1",
             n=83,workers=2,fit=fit,scope="fresh practice sheets; puzzle run requires separate owner gate")


def stage3():
    check()
    verify_build()
    n = read(OUT/"STAGE2.json")["largest_passing_n"]
    if n is None:
        mark("STAGE3",status="gated",reason="no passing four-sheet rung")
        return
    parent = f"rung-{n}"
    plants = [item["name"] for item in plan()[parent]]
    arms = {}
    for mode in ("spaces","move","width-union"):
        if end()-awake()<30:
            break
        phase = f"stage3-{mode}"
        jobs = []
        for case in plants:
            packet = read(PACKETS/f"{case}.json")
            truth = read(ANSWERS/f"{case}.json")
            widths = [width(n)]
            if mode=="spaces":
                packet["flags"] = [[int(x==packet["readers"]-1) for x in row]
                                   for row in truth["plaintext"]]
            elif mode=="move":
                packet["row"] = truth["row"]
            else:
                widths = list(range(max(2,width(n)-3),min(n,width(n)+3)+1))
            label = case+"-"+mode
            p,_ = store_sheet(label,packet)
            jobs.append(dict(label=label,packet=str(p),widths=widths,cap=LADDER_CAP,
                             role="practice",parent=case))
        arms[mode] = wave(phase,jobs,end())
    mark("STAGE3",status="complete" if len(arms)==3 and all(r["all_completed"] for r in arms.values())
         else "awake deadline",n=n,arms=arms)


def run_experiment():
    for step,label in ((stage1,"STAGE1"),(stage2,"STAGE2"),(stage3,"STAGE3")):
        try:
            step()
        except TimeoutError as error:
            mark(label,status="awake deadline",reason=str(error))
            break


def retention():
    own = [p for p in sorted(GEN.rglob("*")) if p.is_file() and GEN/"tmp" not in p.parents]
    total = sum(p.stat().st_size for p in own)
    for path in sorted((GEN/"tmp").iterdir()):
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
    removed = []
    if total > 2**30:
        for path in sorted(RUNS.glob("*/worker.log"),key=lambda p:p.stat().st_size,reverse=True):
            info = pin(path)
            path.unlink()
            removed.append(info)
            total -= info["bytes"]
            if total <= 2**30:
                break
    kept = [pin(p) for p in own if p.is_file()]
    mark("RETAINED",status="retained",owned_bytes=sum(m["bytes"] for m in kept),
         files=kept,purged_logs=removed)


def main():
    if sys.argv[1] == "worker":
        # The frozen worker sees only the named solver packet and its output path.
        worker(read(Path(sys.argv[2])))
        return
    environment(GEN/"tmp")
    start()
    commands = dict(stage0=stage0,freeze=freeze,run=run_experiment,retention=retention)
    commands[sys.argv[1]]()


if __name__ == "__main__":
    main()
