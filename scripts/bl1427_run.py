"""Rebuild and measure exact decision orders on the four step 1421 W4 practices."""
import ctypes
import os
import math
import shutil
import signal
import subprocess
import sys

from lb1394_common import GIB, ROOT, awake, load, pin, utc, verify_pin, write
from ro1421_build import instrument, ordered
from bl1427_build import materialize
from ro1421_trace import log_rows

WORK = ROOT / "generated/bl1427"
OUT = ROOT / "results/w4blind_1427_20261118"
OLD = ROOT / "generated/ro1421"
HISTORY = ROOT / "results/w4order_1421_20261118"
PREVIOUS = "4d3b092bf"
HARD = 14400
CLOSEOUT = 300
FLAGS = ("-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", ROOT / "scripts")
CASES = ("en0", "fi0", "en1", "fi1")
STALLED = ("fi0", "en1")
COMPARISONS = ("en0", "fi1")


def initialize():
    for name in ("tmp", "cache", "inputs", "outputs"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    OUT.mkdir(parents=True, exist_ok=True)
    start = OUT / "START.json"
    if not start.exists():
        # The first clock and disk check preceded reading or editing the project.
        write(start, dict(start_utc="2026-11-18T17:13:17Z", start_awake=544912.789296541,
                          initial_free_bytes=95200000*1024, hard_awake_seconds=HARD,
                          awake_clock="macOS monotonic / CLOCK_UPTIME_RAW",
                          worker_limit=2, rss_limit_bytes=4*GIB, min_free_bytes=6*GIB))
    for variable in ("TMPDIR", "TMP", "TEMP"):
        os.environ[variable] = str(WORK / "tmp")
    os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
    os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache/clang")
    os.environ["PYTHONPYCACHEPREFIX"] = str(WORK / "cache")
    for name in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "NUMEXPR", "BLIS"):
        os.environ[name + "_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def elapsed():
    return awake() - load(OUT / "START.json")["start_awake"]


def checkpoint(name, **fields):
    receipt = dict(utc=utc(), awake_seconds=elapsed(), free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", receipt)
    return receipt


def before(name, reserve=0):
    row = checkpoint(name)
    if row["awake_seconds"] + reserve > HARD - CLOSEOUT:
        raise TimeoutError(f"{name} needs {reserve} awake seconds before closeout")
    if row["free_bytes"] < 6*GIB:
        raise RuntimeError(f"{name} has only {row['free_bytes']} free bytes")
    return row


class TaskInfo(ctypes.Structure):
    # Leading fields of macOS proc_taskinfo. The tail is read by libproc.
    _fields_ = [("virtual", ctypes.c_uint64), ("resident", ctypes.c_uint64),
                ("times", ctypes.c_uint64 * 4), ("counters", ctypes.c_int32 * 12)]


def run(jobs):
    """Monitor and reap at most two owned children with one controller."""
    assert 1 <= len(jobs) <= 2
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    task_info = libproc.proc_pidinfo
    task_info.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int)
    task_info.restype = ctypes.c_int
    active, finished = {}, {}
    try:
        for tag, cmd, cap in jobs:
            launch = before(f"LAUNCH_{tag}", cap)
            with (WORK / "tmp" / f"{tag}.log").open("w") as log:
                start = awake()
                proc = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                        start_new_session=True)
            active[tag] = (proc, start, cap, launch["free_bytes"], 0)
        while active:
            for tag, (proc, start, cap, free, peak) in list(active.items()):
                info = TaskInfo()
                read = task_info(proc.pid, 4, 0, ctypes.byref(info), ctypes.sizeof(info))
                peak = max(peak, info.resident)
                active[tag] = (proc, start, cap, free, peak)
                remaining = min(cap - (awake() - start), HARD - CLOSEOUT - elapsed())
                reason = None
                if proc.poll() is None:
                    if read <= 0:
                        reason = "memory watchdog could not inspect live child"
                    elif peak >= 4*GIB:
                        reason = "4 GiB RSS"
                    elif remaining <= 0:
                        reason = "awake time"
                    elif shutil.disk_usage(ROOT).free < 6*GIB:
                        reason = "6 GiB disk"
                    if reason:
                        try:
                            os.killpg(proc.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                try:
                    code = proc.wait(timeout=max(.01, min(1, remaining)))
                except subprocess.TimeoutExpired:
                    continue
                finished[tag] = dict(returncode=code, watchdog=reason, seconds=awake()-start,
                                     launch_free_bytes=free, peak_rss_bytes=peak, awake_limit=cap)
                del active[tag]
    finally:
        for tag, (proc, start, cap, free, peak) in active.items():
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            finished[tag] = dict(returncode=proc.wait(), watchdog="controller cleanup", seconds=awake()-start,
                                 launch_free_bytes=free, peak_rss_bytes=peak, awake_limit=cap)
        for tag, fields in finished.items():
            checkpoint(f"CHILD_{tag}", **fields)
    for tag, fields in finished.items():
        if fields["returncode"] or fields["watchdog"]:
            log = (WORK / "tmp" / f"{tag}.log").read_text()[-2000:]
            raise RuntimeError(f"{tag} {fields}: {log}")


def git_bytes(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path.relative_to(ROOT)}"], cwd=ROOT, timeout=30)


def check_previous(path):
    assert git_bytes(PREVIOUS, path) == path.read_bytes(), path
    return load(path)


def compile_native(name, source, *libs):
    binary = WORK / name
    run([(f"build_{name}", ["clang++", *FLAGS, source, *libs, "-o", binary], 120)])
    return binary


def result(tag, suffix=""):
    return WORK / "outputs" / (tag + ".json" + ("." + suffix if suffix else ""))


def job(tag, binary, packet, cap, *flags):
    return tag, [binary, packet, result(tag), "--w4", "--w4-index", *flags], cap + 30


def seal(tag):
    return [pin(path) for path in sorted(result(tag).parent.glob(result(tag).name + "*"))
            if path.is_file()]


def stage0():
    import wi1418_run as indexed

    before("STAGE0_START", 960)
    prior = check_previous(HISTORY / "STAGE0.json")
    freeze = check_previous(HISTORY / "FREEZE.json")
    for spec in freeze["dependencies"]:
        verify_pin(spec)
        path = ROOT / spec["path"]
        assert git_bytes(PREVIOUS, path) == path.read_bytes(), path
    source = ROOT / "scripts/fg1386_refill.cpp"
    for target, patch in (("fast", "nc1393_fast"), ("refill", "w4x1414_decoder"),
                          ("indexed", "wi1418_decoder")):
        dest = WORK / f"{target}.cpp"
        dest.unlink(missing_ok=True)
        run([(f"patch_{target}", ["patch", "-s", "-o", dest, source,
                                 "-i", ROOT / f"scripts/{patch}.patch"], 30)])
        source = dest
    baseline_source = verify_pin(prior["source"], source)
    baseline = compile_native("indexed", source)
    variant = WORK / "ordered.cpp"
    variant.write_text(ordered(instrument(source.read_text())))
    variant_source = verify_pin(freeze["source"], variant)
    v1 = compile_native("ordered", variant, "-lcompression")
    for spec in prior["tables"]:
        verify_pin(spec)
    old_packet = OLD / "inputs/pin_fi0.txt"
    lines = old_packet.read_text().splitlines()
    # Byte pin includes the historical tracker fields. Run exactly 5,000 nodes.
    assert lines[-1].split()[-2:] == ["5200", "frequent"]
    lines[-1] = lines[-1].replace(" 5200 frequent", " 5000 frequent")
    packet = WORK / "inputs/pin_fi0.txt"
    packet.write_text("\n".join(lines) + "\n")
    run([job("pin_fi0", baseline, packet, 900)])
    assert load(result("pin_fi0"))["status"] == "NODE_LIMIT"
    prefix = indexed.prefix(OLD / "outputs/pin_fi0.json", result("pin_fi0"))
    assert prefix == prior["prefix"]
    checkpoint("STAGE0", status="PASS", prefix=prefix, packets=[pin(old_packet), pin(packet)],
               baseline_source=baseline_source, v1_source=variant_source,
               binaries=[pin(baseline), pin(v1)], replay=seal("pin_fi0"))



def setup_indexed():
    import wi1418_run as indexed

    indexed.TABLES = OLD / "tables"
    indexed.OLD = ROOT / "generated/w4x1414"
    indexed.WORK = WORK
    return indexed


def case_path(case, suffix="_50.json"):
    if case not in (*CASES, "null", "en2", "fi2"):
        raise ValueError(case)
    return OLD / "inputs" / (case + suffix)


def make_case(case, tag, cap, *, track=False, **kwargs):
    indexed = setup_indexed()
    tracker = case_path(case, ".key") if track else "-"
    source = case_path(case)
    if case in (*CASES, "null"):
        specs = load(HISTORY / "STAGE0.json")["inputs"][case]
    else:
        specs = load(HISTORY / "OPTIONAL_INPUTS.json")["cases"][case]
    verify_pin(specs["packet"], source)
    return indexed.write_packet(WORK / "inputs" / f"{tag}.txt", load(source),
                                cap, tracker=tracker, beam=0, **kwargs)


def verify_truth(case):
    if case in (*CASES, "null"):
        specs = load(HISTORY / "STAGE0.json")["inputs"][case]
        if specs.get("tracker"):
            verify_pin(specs["tracker"], case_path(case, ".key"))
    else:
        specs = load(HISTORY / "OPTIONAL_INPUTS.json")["cases"][case]
    return load(ROOT / verify_pin(specs["answer"], case_path(case, ".truth.json"))["path"])


def walk_record(tag, case, files):
    indexed = setup_indexed()
    output = load(result(tag))
    assert output["status"] == "ALL" and output["distinct_texts"] == 1
    planted = verify_truth(case)
    puzzle = load(case_path(case))
    actual, = indexed.current_texts(result(tag))
    assert actual["plaintext"] == planted["plaintext"]
    assert indexed.physical(actual, puzzle) == indexed.physical(planted, puzzle)
    trace = {}
    groups = []
    picked = []
    chosen = None
    for kind, *fields in log_rows(result(tag, "order.tsv")):
        if kind == "Q":
            serial, depth, priority, language, _, decided, truth = fields
            entry = dict(depth=int(depth), language=float(language), priority=float(priority),
                         hidden=int(decided), truth=bool(int(truth)))
            trace[int(serial)] = entry
            groups.append(entry)
        elif kind == "S":
            serial, rank, children = map(int, fields)
            assert children == len(groups)
            chosen = trace[serial]
            chosen["rank"] = rank
            chosen["siblings"] = children
            chosen["language_tie"] = any(not node["truth"] and node["language"] == chosen["language"]
                                         for node in groups)
            chosen["priority_tie"] = any(not node["truth"] and node["priority"] == chosen["priority"]
                                         for node in groups)
            groups.clear()
        elif kind == "X":
            serial, depth, *_ = map(int, fields[:2])
            assert trace[serial] is chosen and chosen["truth"] and chosen["depth"] == depth == len(picked)
            picked.append(chosen)
    for row in picked:
        next_depth = row["depth"] + 1
        row["children"] = picked[next_depth]["siblings"] if next_depth < len(picked) else 0
    first = next(row["depth"] for row in picked if row["hidden"])
    branching = math.prod(row["children"] for row in picked[:first])
    return dict(blind_length=first, blind_branching=branching, certificate_depth=picked[-1]["depth"],
                blind_binary_splits=sum(row["children"] == 2 for row in picked[:first]),
                exact_characters=1027, depths=picked, files=files)


def walk_order(order):
    binary = WORK / "decision"
    flags = ("--bl-walk", "--ro-diagnose")
    if order:
        flags += ("--bl-order", order)
    for wave in (STALLED, COMPARISONS):
        jobs = []
        for case in wave:
            tag = f"walk_D{order}_{case}"
            packet = make_case(case, tag, 180, track=True)
            jobs.append(job(tag, binary, packet, 180, *flags))
        run(jobs)
        sealed = {tag: seal(tag) for tag, _, _ in jobs}
        checkpoint(f"WALK_D{order}_{wave[0]}_SEALED", files=sealed)
        for case, (tag, _, _) in zip(wave, jobs, strict=True):
            checkpoint(f"WALK_D{order}_{case}", **walk_record(tag, case, sealed[tag]))
    return {case: {key: value for key, value in load(OUT / f"WALK_D{order}_{case}.json").items()
                   if key in ("blind_length", "blind_branching", "certificate_depth", "blind_binary_splits")}
            for case in CASES}


def stage1_baseline():
    before("STAGE1_START", 510)
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    assert not (OUT / "STAGE1_BASELINE.json").exists()
    source = WORK / "decision.cpp"
    source.write_text(materialize((WORK / "ordered.cpp").read_text()))
    binary = compile_native("decision", source, "-lcompression")
    baseline = walk_order(0)
    checkpoint("STAGE1_BASELINE", status="PASS", baseline=baseline, source=pin(source), binary=pin(binary))



def local_and_remote(path):
    assert all(git_bytes(ref, path) == path.read_bytes() for ref in ("HEAD", "origin/main")), path
    return load(path)


def stage1_candidates():
    before("STAGE1_CANDIDATES_START", 1320)
    rule = local_and_remote(OUT / "WALK_RULE.json")
    base = load(OUT / "STAGE1_BASELINE.json")
    for spec in [rule["baseline"], base["source"], base["binary"], *rule["code"]]:
        verify_pin(spec)
    baseline = base["baseline"]
    measurements, verdicts = {}, {}
    for order in rule["candidates"]:
        candidate = walk_order(int(order))
        measurements[order] = candidate
        hard = {case: 100*candidate[case]["blind_branching"] <= baseline[case]["blind_branching"]
                for case in STALLED}
        comparisons = {case: candidate[case]["blind_branching"] <= baseline[case]["blind_branching"]
                       for case in COMPARISONS}
        verdicts[order] = dict(stalled=hard, comparisons=comparisons,
                               eligible=all(hard.values()) and all(comparisons.values()))
        checkpoint(f"WALK_D{order}", results=candidate, **verdicts[order])
    eligible = [order for order, verdict in verdicts.items() if verdict["eligible"]]
    simplicity = list(map(str, rule["simpler_first"]))
    eligible.sort(key=lambda order: (max(measurements[order][case]["blind_branching"] for case in STALLED),
                                     math.prod(measurements[order][case]["blind_branching"] for case in STALLED),
                                     simplicity.index(order)))
    checkpoint("STAGE1", status="GO" if eligible else "STOP_SELECTION_RULE", baseline=baseline,
               measurements=measurements, verdicts=verdicts, chosen=eligible[:2],
               rule=pin(OUT / "WALK_RULE.json"))


def freeze_walk_rule():
    before("WALK_RULE_START")
    baseline = load(OUT / "STAGE1_BASELINE.json")
    assert baseline["status"] == "PASS"
    assert not any((OUT / f"WALK_D{i}.json").exists() for i in (1, 2, 3))
    checkpoint("WALK_RULE", status="BEFORE_CANDIDATE_WALKS", baseline=pin(OUT / "STAGE1_BASELINE.json"),
               code=[pin(ROOT / "scripts" / name) for name in
                     ("bl1427_build.py", "bl1427_choice.h", "bl1427_run.py")],
               metric="First planted node with at least one decided hidden character. Multiply "
                      "accepted child counts at all parent depths strictly below that node depth. "
                      "Include the split that enters the first scored depth.",
               selection="Require branching at most 1/100 of the baseline independently on fi0 and "
                         "en1, and at most the original branching independently on en0 and fi1. "
                         "Take at most two. Prefer lower worst stalled branching, then lower product "
                         "of the two stalled branch counts, then the simpler order.",
               candidates={
                   "1": "D1 reveal-first. For each distinct live blocker in the nine partial traces, "
                        "probe the original binary split. Maximize mean new hidden characters over "
                        "propagated, trace-consistent arms. Ties use the fewest legal move rows, then "
                        "fewest values, nearest hidden position, most blocked messages, and cell index.",
                   "2": "D2 forced-first. Probe the live blockers plus the tightest forward cell "
                        "of each row or name table. Prefer one surviving arm, then the fewest "
                        "legal move rows and the D1 secondary ties. A zero-arm split proves a dead node.",
                   "3": "D3 nearest hidden. The baseline spends 43 binary splits on each stalled path. "
                        "Try the live blocker closest to a hidden position, with ties by fewest "
                        "cell values, most blocked messages, and cell index, without lookahead.",
               },
               name_table_tie_count="Number of legal values at the chosen name position.",
               no_blocker_fallback="The original prefix or remaining-key choice.",
               simpler_first=[3, 1, 2])


if __name__ == "__main__":
    initialize()
    stage = sys.argv[1]
    try:
        globals()[stage]()
    except Exception as exc:
        checkpoint("BLOCKER", stage=stage, detail=f"{type(exc).__name__}: {exc}")
        raise
