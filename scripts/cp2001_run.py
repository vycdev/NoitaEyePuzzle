"""Freeze and supervise the bounded CP-SAT practice comparison."""
import fcntl
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from time import sleep

import ortools

from cp2001_data import (CLOCK, CONTROL_KINDS, CONTROL_PARENTS, CONTROL_SEED, DEV, OUT, PAIRED,
                         ROOT, WORK, awake, begin, canonical_key, checkpoint, environment, free_disk,
                         grade, pattern, pin, read, remaining, utc, verify, write)
from cp2001_fresh import FRESH, FRESH_CONTROLS, generate, seeds, specification
from cp2001_model import EXTEND_BEYOND_FAILURE, FINAL_LOOKAHEAD, PARAMETERS, WARM
from cp2001_oracle import TOY_LAYOUTS, TOY_SEED

MEMORY_LIMIT = 5 << 30
MAX_WORKERS = 2
CLOSEOUT_RESERVE = 120
LAUNCHER = WORK / "cp2001_limit"
START = OUT / "START.json"
DEV_CONTROLS = tuple(f"{tag}-{kind}" for tag in CONTROL_PARENTS for kind in CONTROL_KINDS)
FRESH_NULLS = tuple(f"{tag}-{kind}" for tag in FRESH_CONTROLS for kind in CONTROL_KINDS)
PRESOLVED = re.compile(r"^Presolved .* model|^#Variables:|^#k\w+|^#\d+\s|^#Done")


def git(*args):
    return subprocess.check_output(("git", *args), text=True, cwd=ROOT).strip()


def require_pushed(path):
    rel = str(path.relative_to(ROOT))
    assert not git("status", "--porcelain", "--", rel)
    commit = git("log", "-1", "--format=%H", "--", rel)
    assert commit
    git("fetch", "origin", "main")
    git("merge-base", "--is-ancestor", commit, "origin/main")
    return commit


def freeze():
    assert not START.exists()
    practice = {tag: read(WORK / "oracle" / f"{tag}.json") for tag in (*DEV, PAIRED)}
    assert all(row["status"] == "PASS" for row in practice.values())
    toy_receipt = read(OUT / "TOYS.json")
    assert toy_receipt["status"] == "PASS"
    checkpoint("STAGE1", status="PASS", fixed_assignments=practice, toys=pin(OUT / "TOYS.json"))
    files = [*sorted((ROOT / "scripts").glob("cp2001_*")),
             ROOT / "scripts/sh1723_limit.c", ROOT / "scripts/ft1578_runtime.py",
             ROOT / "scripts/cz1759_model.py", ROOT / "scripts/cz1760_packets.py",
             ROOT / "scripts/ra1941_model.py", ROOT / "scripts/ra1941_practice.py",
             ROOT / "scripts/nj1775_model.py", ROOT / "scripts/nj1775_run.py",
             ROOT / "scripts/cd1917_intake.py"]
    source = [pin(path) for path in files]
    or_binary = next(Path(ortools.__file__).parent.glob("sat/python/cp_model_helper*.so"))
    plan = dict(version="cp2001-v1", family="Separator16, m=16, no supplied key components",
                scope="Synthetic practice only", input=pin(OUT / "STAGE0.json"),
                start_clock=read(CLOCK), source=source, launcher=pin(LAUNCHER),
                ortools=ortools.__version__, ortools_binary=pin(or_binary), python=sys.version,
                max_workers=MAX_WORKERS, workers_per_case=PARAMETERS["num_workers"],
                memory_private_bytes=MEMORY_LIMIT, awake_seconds=14400, closeout_reserve=CLOSEOUT_RESERVE,
                executable=sys.executable, parameters=PARAMETERS, warm_lookaheads_wall_seconds=WARM,
                final_lookahead=FINAL_LOOKAHEAD, extend_beyond_failure=EXTEND_BEYOND_FAILURE,
                toy_seed=toy_receipt["seed"], toy_layouts=TOY_LAYOUTS, dev_control_seed=CONTROL_SEED,
                scoring="First full CP candidate only. Require exact physical replay of all nine "
                        "messages, with one optimum renaming of letters absent from the crib. "
                        "Development reads require at least 98 percent. Fresh reads require 100 percent.",
                axes="Read, advance +1, then apply one 16-support bijection on space only. "
                     "As in jc1966-v2, allow any distinct reader sites. The generator samples separated sites.",
                symmetry="Rotate space site to zero, index known letters by first crib occurrence, "
                         "and order absent labels by reader position.",
                cutoffs=dict(stage2=dict(k=36, cpu_seconds=900, cases=[*DEV, PAIRED, *DEV_CONTROLS],
                                         gate="3/4 archived dev reads plus zero control keys"),
                             stage3=dict(k=24, cpu_seconds=1800, cases=DEV, gate="2/4 dev reads"),
                             stage3_info=dict(k=30, cpu_seconds=1800, cases=DEV,
                                              trigger="Run once only if 24-cell gate misses"),
                             stage4=dict(k=24, cpu_seconds=1800, cases=[*FRESH, *FRESH_NULLS],
                                         gate="3/4 exact reads per language and zero control keys",
                                         required_remaining_awake=9000)),
                fresh_generator=specification(),
                fresh_seed_policy="Draw eight independent 128-bit seeds once after the stage-3 gate. "
                                  "Commit and push seeds before generating the decks. Seal all outputs before grading.")
    write(START, plan)


class Child:
    def __init__(self, directory, input_path, budget):
        self.folder = directory
        self.launch = utc()
        self.start = awake()
        with (directory / "launch.log").open("w") as output:
            self.process = subprocess.Popen([str(LAUNCHER), str(MEMORY_LIMIT), str(budget), sys.executable,
                                            "-B", str(ROOT / "scripts/cp2001_worker.py"), str(input_path),
                                            str(directory)], stdout=output, stderr=subprocess.STDOUT)

    def collect(self, blocking=False):
        pid, status, usage = os.wait4(self.process.pid, 0 if blocking else os.WNOHANG)
        if not pid:
            return None
        self.process.returncode = os.waitstatus_to_exitcode(status)
        return dict(launch_utc=self.launch, finish_utc=utc(), pid=pid, reaped=True,
                    awake_seconds=round(awake() - self.start, 6),
                    cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                    peak_rss_bytes=usage.ru_maxrss, returncode=self.process.returncode)

    def stop(self):
        try:
            os.kill(self.process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def probe_log(folder):
    results = {}
    path = folder / "solver.log"
    if not path.exists():
        return results
    with path.open() as stream:
        attempt = None
        phase, original, presolved, progress = None, None, None, None
        for line in stream:
            row = line.strip()
            if row.startswith("CP2001_ATTEMPT "):
                attempt = row.split()[1]
                original, presolved, progress = [], [], []
                results[attempt] = dict(initial=original, presolved=presolved, progress=progress)
                phase = original
            elif attempt and row.startswith("Presolved"):
                phase = presolved
            elif attempt and PRESOLVED.match(row):
                if row.startswith("#Variables:") or row.startswith("#k"):
                    phase.append(row)
                elif len(progress) < 12:
                    progress.append(row)
            elif attempt and ("Starting sequential search" in row or "Problem closed by presolve" in row):
                progress.append(row)
    return results


def case_finish(name, tag, budget, child, process, *, deadline=False):
    folder = child.folder
    worker = read(folder / "worker.json") or {}
    key_file = folder / "key.json"
    status = worker.get("status")
    if deadline:
        status = "HARD_AWAKE_STOP"
    elif process["returncode"] in (-signal.SIGPROF, -signal.SIGXCPU):
        status = "CPU_CAP"
    elif process["returncode"] != 0:
        error = (folder / "launch.log").read_text()
        status = "MEMORY_CAP" if re.search(r"bad_alloc|Cannot allocate memory|Out of memory", error, re.I) else "ERROR"
    elif status == "RUNNING" or not status:
        status = "ERROR"
    row = dict(status=status, process=process, cpu_budget=budget, worker=worker,
               search_log=probe_log(folder),
               input=pin(folder / "input.json"),
               launcher_log=pin(folder / "launch.log"),
               solver_log=pin(folder / "solver.log") if (folder / "solver.log").exists() else None,
               witness=pin(key_file) if status == "KEY" else None)
    if status in ("ERROR", "MEMORY_CAP"):
        row["error_tail"] = (folder / "launch.log").read_text()[-1500:]
    checkpoint(name + "_case_" + tag, **row)
    print(f"{name} {tag}: {status}, {process['cpu_seconds']:.2f} CPU s", flush=True)


def launch(name, tag, data, k, budget):
    free_disk()
    directory = WORK / name / tag
    directory.mkdir(parents=True, exist_ok=True)
    attempt = directory / f"attempt-{len(list(directory.glob('attempt-*'))) + 1:02d}"
    attempt.mkdir()
    verify(data["packet"])
    case = read(ROOT / data["packet"]["path"])
    assert all(len(line) >= k for line in case["pattern"])
    case["pattern"], _ = pattern([line[:k] for line in case["pattern"]], case["reader_count"] - 1)
    path = attempt / "input.json"
    write(path, case)
    return Child(attempt, path, budget)


def panel(name, tags, data, k, budget):
    begin(name)
    todo = [tag for tag in tags if not (OUT / f"{name}_case_{tag}.json").exists()]
    active = {}
    deadline = False
    try:
        while todo or active:
            if remaining() <= CLOSEOUT_RESERVE:
                deadline = True
                break
            while todo and len(active) < MAX_WORKERS:
                tag = todo.pop(0)
                active[tag] = launch(name, tag, data[tag], k, budget)
            for tag, child in tuple(active.items()):
                result = child.collect()
                if result is not None:
                    del active[tag]
                    case_finish(name, tag, budget, child, result)
            if active:
                sleep(3)
    finally:
        for child in active.values():
            child.stop()
        for tag, child in active.items():
            result = child.collect(blocking=True)
            if deadline:
                case_finish(name, tag, budget, child, result, deadline=True)
    sealed = {tag: read(OUT / f"{name}_case_{tag}.json") for tag in tags}
    checkpoint(name + "_SEALED", statuses={t: r["status"] if r else "UNSTARTED" for t, r in sealed.items()},
               case_receipts={t: pin(OUT / f"{name}_case_{t}.json") for t, r in sealed.items() if r},
               outputs={t: r["witness"] for t, r in sealed.items() if r and r["witness"]})
    graded = {}
    for tag, row in sealed.items():
        if not row:
            graded[tag] = dict(status="UNSTARTED")
            continue
        record = data[tag]
        summary = dict(status=row["status"], reencrypted_messages=0, exact_read=False,
                       equivalent_98=False, cpu_seconds=row["process"]["cpu_seconds"],
                       peak_rss_bytes=row["process"]["peak_rss_bytes"])
        if "prior_status" in record and k == 36:
            summary.update(archived_status=record["prior_status"], archived_cpu_seconds=record["prior_cpu_seconds"])
        if row["witness"] is not None:
            verify(row["witness"])
            verify(row["input"])
            found = read(ROOT / row["witness"]["path"])
            case = read(ROOT / row["input"]["path"])
            summary["reencrypted_messages"] = row["worker"]["reencrypted_messages"]
            if "answer" in record:
                verify(record["answer"])
                key = canonical_key(case, read(ROOT / record["answer"]["path"]))
                summary.update(grade(case, found, key))
        graded[tag] = summary
    return graded


def completed(cases):
    return all(row["status"] in ("KEY", "KEYLESS", "CPU_CAP", "MEMORY_CAP", "UNKNOWN") for row in cases.values())


def staged(name, data, *, mode=None):
    path = OUT / f"{name}.json"
    if path.exists():
        return read(path)
    stage = {"STAGE2": (36, 900, (*DEV, PAIRED, *DEV_CONTROLS)),
             "STAGE3": (24, 1800, DEV),
             "K30": (30, 1800, DEV),
             "STAGE4": (24, 1800, (*FRESH, *FRESH_NULLS))}
    k, cap, tags = stage[name]
    cases = panel(name, tags, data, k, cap)
    parents = FRESH if name == "STAGE4" else DEV
    nulls = FRESH_NULLS if name == "STAGE4" else DEV_CONTROLS if name == "STAGE2" else ()
    hits = [tag for tag in parents if cases[tag].get("exact_read" if name == "STAGE4" else "equivalent_98")]
    control_keys = sum(cases[tag]["status"] == "KEY" for tag in nulls)
    language = {lang: sum(tag.startswith(lang) for tag in hits) for lang in ("EN", "FI")} if name == "STAGE4" else {}
    passed = ({"STAGE2": len(hits) >= 3, "STAGE3": len(hits) >= 2, "K30": False,
               "STAGE4": all(num >= 3 for num in language.values())}[name] and control_keys == 0)
    status = ("INCOMPLETE" if not completed(cases) else "INFO" if name == "K30"
              else "PASS" if passed else "GATE_FAIL")
    return checkpoint(name, status=status, k=k, budget=cap, dev_or_fresh_reads=len(hits),
                      control_keys=control_keys, by_language=language, cases=cases, mode=mode)


def push_seeds(*paths):
    relative = [str(path.relative_to(ROOT)) for path in paths]
    if git("status", "--porcelain", "--", *relative):
        git("add", "--", *relative)
        subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT, check=True)
        git("commit", "-m", "Record step 2001 fresh Separator16 seeds", "--", *relative)
    try:
        return require_pushed(paths[0])
    except subprocess.CalledProcessError:
        for _ in range(6):
            if remaining() <= CLOSEOUT_RESERVE:
                raise TimeoutError("Fresh seeds could not be pushed before the closeout reserve")
            try:
                git("push", "origin", "main")
            except subprocess.CalledProcessError:
                git("pull", "--rebase", "origin", "main")
            else:
                return require_pushed(paths[0])
        raise RuntimeError("Six fresh seed push attempts were rejected")


def run():
    begin("EXECUTION")
    plan = read(START)
    commit = require_pushed(START)
    for spec in [*plan["source"], plan["launcher"], plan["ortools_binary"], plan["input"]]:
        verify(spec)
    assert (plan["ortools"], plan["python"]) == (ortools.__version__, sys.version)
    dev = read(OUT / "STAGE0.json")["cases"]
    check = staged("STAGE2", dev, mode=commit)
    if check["status"] != "PASS":
        checkpoint("STOP", status="STAGE2_GATE", disposition=check["status"],
                   skipped=["24-cell dev", "30-cell information", "24-cell fresh"])
        return
    check = staged("STAGE3", dev)
    if check["status"] != "PASS":
        if check["status"] == "GATE_FAIL":
            staged("K30", dev)
        checkpoint("STOP", status="STAGE3_GATE", disposition=check["status"], skipped=["24-cell fresh"])
        return
    held = remaining() < 9000
    target = seeds()
    handoff = OUT / "FRESH_HANDOFF.json"
    if not handoff.exists():
        checkpoint("FRESH_HANDOFF", status="DEFERRED" if held else "READY", seeds=pin(target))
    fresh_handoff = read(handoff)
    seed_commit = push_seeds(target, handoff)
    if fresh_handoff["status"] == "DEFERRED":
        checkpoint("STOP", status="FRESH_DEFERRED", skipped=["24-cell fresh"])
        return
    begin("FRESH_GENERATION")
    fresh = read(OUT / "FRESH_PACKETS.json")
    if fresh is None:
        data = generate(plan)
    else:
        data = fresh["cases"]
    check = staged("STAGE4", data, mode=seed_commit)
    checkpoint("STOP", status="STAGE4_DONE", disposition=check["status"], skipped=[])


def interrupt(signum, _frame):
    raise KeyboardInterrupt(f"Supervisor received signal {signum}")


if __name__ == "__main__":
    environment(WORK / "cache")
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    with (WORK / "supervisor.lock").open("w") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        {"freeze": freeze, "run": run}[sys.argv[1]]()
