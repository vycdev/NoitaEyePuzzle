"""Rebuild the pinned reader and measure exact-support Separator refutations."""
from importlib.metadata import version
from pathlib import Path
import resource
import shutil
import signal
from statistics import median
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import absent_letters, replay, replay_class
from jl1966_cases import at_zero
import mf1956_run as guard
from wf1995_portfolio import ordered_sizes


OUT = ROOT / "results/sizerefute_2010_20261128"
WORK = OUT / "generated"
ARCHIVE = Path("/Users/vycdev/code/NoitaEyePuzzle")
WIDE = Path("results/widesep_1993_20261128")
FIX = Path("results/widefix_1995_20261128")
SEED = Path("results/seedjoin_1999_20261128")
BUILD = WORK / "build"
WORKER = ROOT / "scripts/sr2010_worker.py"
CAP = 20
DECKS = {"EN1-m11": 11, "EN2-m21": 21, "FI1-m21": 21, "FI2-m11": 11, "1999-EN1-m16": 16}


def checkpoint(label, status, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, status=status, **fields)
    write(OUT / f"{label}.json", row)
    print(label, status, row["awake_seconds"], flush=True)
    return row


def begin(label):
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + start["hard_awake_seconds"] - 180
    free_disk()
    if awake() >= deadline:
        raise TimeoutError(f"Deadline before {label}")
    checkpoint(f"{label}_START", "RUNNING", deadline_awake=deadline)
    return deadline


def checked_archive(spec):
    path = ARCHIVE / spec["path"]
    verify(spec, path)
    return path


def matching_receipt(relative):
    return checked_archive(pin(ROOT / relative))


def rebuild(plan, portfolio):
    specs = plan["builds"]["ws1993"]
    frozen = read(checked_archive(specs["freeze"]))
    sources = {spec["path"]: spec for spec in [*frozen["source"], *plan["sources"], *portfolio["sources"]]}
    for spec in sources.values():
        verify(spec)
    for spec in [*plan["sources"], *portfolio["sources"]]:
        path = ROOT / spec["path"]
        compile(path.read_bytes(), str(path), "exec")
    free_disk()
    runtime = dict(python=sys.version, python_sat=version("python-sat"), scipy=version("scipy"),
                   compiler=subprocess.check_output(["clang", "--version"], text=True, timeout=30).strip())
    for name, actual in runtime.items():
        if actual != frozen[name]:
            raise ValueError(f"Frozen runtime mismatch: {name}")
    BUILD.mkdir(exist_ok=True)
    old_library = ARCHIVE / WIDE / "generated/mf1956_vm.dylib"
    checked_archive(frozen["guard_library"])
    launcher = BUILD / "ws1993_limit"
    library = BUILD / "mf1956_vm.dylib"
    for command in (["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(launcher)],
                    ["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
                     f"-Wl,-install_name,{old_library}", "-o", str(library)]):
        free_disk()
        subprocess.run(command, check=True, timeout=60)
    return dict(launcher=verify(specs["launcher"], launcher), library=verify(specs["guard_library"], library),
                inherited=specs["freeze"], source_count=len(sources), portfolio_sources=portfolio["sources"],
                runtime=runtime)


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("Awake limit before reader launch")
    target, archive_worker = args
    invocation = (["scripts/wf1995_worker.py", "ws1993"] if archive_worker else [str(WORKER)])
    cmd = [str(BUILD / "ws1993_limit"), str(5 << 30), str(cap), sys.executable, "-B",
           *invocation, str(target), str(BUILD)]
    with log.open("xb") as stream:
        process = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=process, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def run_batch(jobs, deadline, *, archive_worker=False):
    guard.launch = launch
    return guard.run_batch([(tag, (path, archive_worker), path.with_name("worker.log"), cap)
                            for tag, path, cap in jobs], deadline)


def grade_slice(path, m, cap, result, *, archive_worker=False):
    packet = read(path)
    assert packet["width"] == [m, m]
    assert all(len(line) == 36 for line in packet["pattern"])
    status = read(path.with_name("status.json")) or {}
    decision = read(path.with_name("decision.json")) or {}
    witness_path = path.with_name("witnesses.json")
    witnesses = read(witness_path) or []
    if archive_worker and witnesses:
        decision = dict(status="KEY", cpu=read(path.with_name("first_key_cpu.json")))
    cpu = decision.get("cpu")
    process_cpu = result.get("process_cpu_seconds")
    code = result.get("returncode")
    timed_out = (code in (-signal.SIGPROF, -signal.SIGXCPU) or
                 (code == -signal.SIGKILL and process_cpu is not None and process_cpu >= cap))
    count = 0
    if witnesses:
        assert len(witnesses) == 1
        count = replay(dict(at_zero(packet), width=m), witnesses[0])
        assert count == 9
    verdict = result.get("watchdog") or "ERROR"
    if not result.get("watchdog"):
        if decision.get("status") == "KEY" and witnesses and (code == 0 or timed_out):
            verdict = "KEY" if cpu <= cap else "CAPPED"
        elif (code == 0 and status.get("status") == decision.get("status") == "KEYLESS"
              and not witnesses):
            verdict = "KEYLESS" if cpu <= cap else "CAPPED"
        elif timed_out:
            verdict = "CAPPED"
    return dict(m=m, status=verdict, decision_cpu_seconds=cpu, process_cpu_seconds=process_cpu,
                reencrypted_messages=count, witness=pin(witness_path) if witnesses else None,
                input=pin(path), returncode=code, watchdog=result.get("watchdog"),
                awake_seconds=result.get("awake_seconds"), worker_shape=status.get("shape", {}).get("engine"),
                peak_sampled_threads=result.get("peak_sampled_threads"),
                peak_rss_bytes=result.get("peak_rss_bytes"), cpu_cap_seconds=cap)


def intake():
    deadline = begin("STAGE0")
    freeze_path = matching_receipt(FIX / "FREEZE.json")
    portfolio_path = matching_receipt(FIX / "PORTFOLIO_FREEZE.json")
    plan, portfolio = read(freeze_path), read(portfolio_path)
    artifacts = rebuild(plan, portfolio)
    sizes = ordered_sizes(plan)
    assert sizes == portfolio["ordered_sizes"] == list(range(2, 36))
    receipt_path = matching_receipt(FIX / "STAGE1.json")
    old = read(receipt_path)["cases"]["FI2-m11"]
    source, witness = (checked_archive(old[name]) for name in ("input", "witnesses"))
    target = WORK / "intake/input.json"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(source, target)
    cap = plan["stage1"]["cap_cpu_seconds"]
    results = run_batch([("intake", target, cap)], deadline, archive_worker=True)
    row = grade_slice(target, 11, cap, results["intake"], archive_worker=True)
    case = at_zero(read(target))
    expected = read(witness)[0]
    assert replay(dict(case, width=11), expected) == 9
    actual = read(target.with_name("witnesses.json"))
    assert row["status"] == "KEY" and actual
    absent = absent_letters(case)
    assert replay_class(actual[0]["plaintext"], absent) == replay_class(expected["plaintext"], absent)
    checkpoint("STAGE0", "PASS", builds=artifacts, portfolio_freeze=pin(portfolio_path),
               build_freeze=pin(freeze_path), replay_archive=old["witnesses"], replay=row,
               same_key=actual[0] == expected, same_replay_class=True, sizes=sizes)


def profile_inputs():
    dev = read(matching_receipt(WIDE / "DEV_PACKETS.json"))
    assert dev["k"] == 36
    sources = {tag: checked_archive(dev["files"][tag]) for tag in DECKS if not tag.startswith("1999-")}
    packet_file = matching_receipt(SEED / "FRESH_PACKETS.json")
    packet = read(packet_file)["EN1"]
    assert packet["width"] == 16
    paths = {tag: read(path) for tag, path in sources.items()} | {"1999-EN1-m16": packet}
    pins = {tag: pin(path) for tag, path in sources.items()}
    pins["1999-EN1-m16"] = dict(pin(packet_file), packet="EN1")
    return paths, pins


def summarize(profiles):
    summary = {}
    for tag, rows in profiles.items():
        true = next(row for row in rows if row["m"] == DECKS[tag])
        wrong = [row for row in rows if row is not true]
        proofs = [row["decision_cpu_seconds"] for row in wrong if row["status"] == "KEYLESS"]
        summary[tag] = dict(true_m=DECKS[tag], true_status=true["status"], true_cpu=true["process_cpu_seconds"],
                            true_decision_cpu=true["decision_cpu_seconds"], wrong_keyless=len(proofs),
                            wrong_keyless_median_cpu=median(proofs) if proofs else None,
                            wrong_keyless_max_cpu=max(proofs, default=None),
                            wrong_capped=sum(row["status"] == "CAPPED" for row in wrong),
                            wrong_verified_keys=[row["m"] for row in wrong if row["reencrypted_messages"]],
                            accounted_cpu=sum(row["process_cpu_seconds"] or 0 for row in rows))
    return summary


def profile():
    deadline = begin("STAGE1")
    intake_result = read(OUT / "STAGE0.json")
    assert intake_result["status"] == "PASS"
    for field in ("launcher", "library"):
        verify(intake_result["builds"][field])
    inputs, pins = profile_inputs()
    sizes = intake_result["sizes"]
    checkpoint("PROFILE_PLAN", "READY", sources=pins, true_sizes=DECKS, sizes=sizes,
               cells_per_message=36, named_letters=0, supplied_key_components=0,
               encoding="ws1993-v1 singleton range selects jc1966-v2 exact support",
               keyless_threshold=28, deck_threshold=4, cpu_cap_seconds=CAP,
               maximum_solver_workers=2, sources_for_run=[pin(Path(__file__)), pin(WORKER)])
    jobs = []
    for m in sizes:
        for tag, packet in inputs.items():
            path = WORK / "profile" / tag / f"m{m:02d}" / "input.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            write(path, dict(packet, width=[m, m]))
            jobs.append(((tag, m), path, CAP))
    profiles = {tag: [] for tag in inputs}
    progress_file = WORK / "profile_progress.json"
    for offset in range(0, len(jobs), 10):
        batch = jobs[offset:offset + 10]
        raw = run_batch(batch, deadline)
        for (tag, m), path, cap in batch:
            row = grade_slice(path, m, cap, raw[tag, m])
            profiles[tag].append(row)
            if row["status"] not in {"KEY", "KEYLESS", "CAPPED"}:
                write(progress_file, profiles)
                raise RuntimeError(f"Unexpected result for {tag} m={m}: {row['status']}")
        write(progress_file, profiles)
        print(f"Profile {offset + len(batch)}/{len(jobs)} complete at {utc()}", flush=True)
    summary = summarize(profiles)
    qualifying = sum(deck["wrong_keyless"] >= 28 for deck in summary.values())
    fell = any(deck["true_status"] == "KEYLESS" for deck in summary.values())
    checkpoint("STAGE1", "PASS" if qualifying >= 4 and not fell else "GATE_FAIL",
               cases=profiles, summary=summary, qualifying_decks=qualifying, true_size_refuted=fell,
               total_process_cpu_seconds=sum(deck["accounted_cpu"] for deck in summary.values()),
               controller_cpu_seconds=sum(resource.getrusage(resource.RUSAGE_SELF)[:2]))


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    {"intake": intake, "profile": profile}[sys.argv[1]]()
