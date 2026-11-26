"""Isolate the support-only workers and grade their sealed development menus."""

from collections import Counter, deque
import os
from pathlib import Path
from random import Random
import signal
import subprocess
import sys
import time
from types import SimpleNamespace

from ft1578_runtime import task_info
from sp1809_run import OUT, ROOT, WORK, awake, checkpoint, free_disk, pin, read, verify, write
from sp1809_support import MENU_CAP, RESET_HORIZON, SHORT_GAP, SupportSAT, case_from, extract
from wd1806_data import ARCHIVE_WORK, DEVELOPMENT, LIMIT

SHUFFLE = "w6-en-shuffle"
SHUFFLE_SEED = 18090003
CPU_CAP = 600
ENTRY = ROOT / "scripts/sp1809_run.py"


def input_path(tag):
    return WORK / "inputs" / f"{tag}.json"


def output_path(tag):
    return WORK / "solve" / f"{tag}.json"


def expose_packets():
    from lw1780_layout import check_packet

    refs = read(OUT / "STAGE0.json")["replays"]
    for tag in DEVELOPMENT:
        packet = read(ROOT / verify(refs[tag]["packet"])["path"])
        check_packet(packet)
        assert not packet["names"] and packet["moves"] == [[0, list(range(packet["n"]))]]
        assert all(isinstance(x, int) for text in packet["crib"] for x in text)
        write(input_path(tag), {k: packet[k] for k in ("n", "a", "sites", "crib", "ciphertext")})
    packet = read(input_path("w6-en"))
    rng = Random(SHUFFLE_SEED)
    differences = 0
    for text in packet["crib"]:
        tail = text[1:]
        original = tail.copy()
        rng.shuffle(tail)
        assert Counter(tail) == Counter(original)
        text[1:] = tail
        differences += sum(x != y for x, y in zip(tail, original, strict=True))
    write(input_path(SHUFFLE), packet)
    return differences


def allow_only_packet(paths):
    paths = {p.resolve() for p in paths}
    protected = tuple(ROOT / folder for folder in ("data", "generated", "notes", "raw", "results", "scratch"))

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            candidate = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            other_lane = any(part.startswith(ROOT.name + "-") for part in candidate.parts)
            if candidate not in paths and (other_lane or any(candidate.is_relative_to(folder) for folder in protected)):
                raise PermissionError(f"No access to unexported puzzle data: {candidate}")
        if event in {"subprocess.Popen", "os.exec", "os.posix_spawn", "os.fork"}:
            raise PermissionError("Support workers use a single process")

    sys.addaudithook(guard)


def make_menus(packet, destination):
    started = time.process_time()
    case = case_from(packet)
    paths = extract(case)
    row = dict(status="RUNNING", paths=paths.counts, support_clauses=len(paths.clauses),
               clause_sizes=dict(Counter(map(len, paths.clauses))), menus={}, exact_six_menus={})

    def save(status="RUNNING"):
        write(destination, dict(row, status=status, cpu_seconds=time.process_time() - started))

    with SupportSAT(case, paths, 6) as sat:
        row.update(used=sat.used, frequencies=sat.frequencies, base_cnf_clauses=sat.sat.nof_clauses())
        if not sat.solve():
            save("UNSAT")
            return
        for letter in sat.used:
            row["menus"][str(letter)] = sat.menu(letter)
            save()
        row["base_menu_solve_calls"] = sat.solve_calls
        row["base_menus_cpu_seconds"] = time.process_time() - started
        save()
        row["forced"] = sorted(sat.forced())
        row["backbone_solve_calls"] = sat.solve_calls - row["base_menu_solve_calls"]
        save()

    # This secondary diagnostic removes the cardinality ranking disadvantage
    # for an exact-six plant. The main gate uses only the legal at-most-six menus.
    with SupportSAT(case, paths, 6, exact_width=True) as exact:
        if exact.solve():
            for letter in exact.used:
                row["exact_six_menus"][str(letter)] = exact.menu(letter, minimum=6)
                save()
            row["exact_six_status"] = "SAT"
        else:
            row["exact_six_status"] = "UNSAT"
        row["exact_six_solve_calls"] = exact.solve_calls
    save("COMPLETE")


def worker(tag):
    from w83_1758_runtime import check_limit

    check_limit(LIMIT)
    if tag == "soundness":
        from sp1809_checks import known_checks, toy_checks

        write(output_path(tag), dict(status="PASS", toys=toy_checks(),
                                     known_keys=known_checks([read(input_path(t)) for t in DEVELOPMENT])))
        return
    destination = output_path(tag)
    allow_only_packet([input_path(tag), destination, destination.with_suffix(".json.tmp")])
    make_menus(read(input_path(tag)), destination)


def start_worker(tag):
    free = free_disk()
    log = WORK / "logs" / f"{tag}.log"
    args = (ARCHIVE_WORK / "assets/footprint", LIMIT, CPU_CAP, sys.executable, "-B", ENTRY, "worker", tag)
    with log.open("w") as stream:
        proc = subprocess.Popen(list(map(str, args)), stdout=stream, stderr=subprocess.STDOUT)
    return SimpleNamespace(process=proc, log=log, free=free, start=awake(), peak=0, threads=0)


def finish_worker(job, stop=None):
    process = job.process
    pid, code, usage = os.wait4(process.pid, os.WNOHANG)
    if not pid:
        rss, _, threads = task_info(process.pid)
        job.peak, job.threads = max(job.peak, rss), max(job.threads, threads)
        if stop is None:
            return None
        process.kill()
        _, code, usage = os.wait4(process.pid, 0)
    process.returncode = code = os.waitstatus_to_exitcode(code)
    confirmed = f"FOOTPRINT_ACTIVE {LIMIT}\n" in job.log.read_text()
    peak = max(job.peak, usage.ru_maxrss)
    if stop is None:
        if confirmed and code == 0:
            stop = "FINISHED"
        elif confirmed and code in {-signal.SIGPROF, -signal.SIGXCPU}:
            stop = "CPU_CAP"
        elif confirmed and code == -signal.SIGKILL and peak >= LIMIT * .9:
            stop = "MEMORY_CAP"
        else:
            stop = "ERROR"
    return dict(status=stop, returncode=code, reaped=True, cpu_seconds=usage.ru_utime + usage.ru_stime,
                awake_seconds=awake() - job.start, peak_rss_bytes=peak, peak_sampled_threads=job.threads,
                footprint_bytes=LIMIT, footprint_confirmed=confirmed, disk_free_bytes=job.free, log=pin(job.log))


def run_workers(tags, deadline, receipt):
    active, results = {}, {}
    pending = deque(tags)
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < deadline:
                tag = pending.popleft()
                active[tag] = start_worker(tag)
            for tag, job in list(active.items()):
                result = finish_worker(job, "STAGE_TIME_LIMIT" if awake() >= deadline else None)
                if result is not None:
                    del active[tag]
                    results[tag] = result
                    write(receipt, results)
                    print(tag, result["status"], round(result["cpu_seconds"], 3), flush=True)
            if not active and awake() >= deadline:
                break
            if active:
                time.sleep(.25)
    finally:
        for tag, job in active.items():
            results[tag] = finish_worker(job, "INTERRUPTED")
        write(receipt, results)
    for tag in pending:
        results[tag] = dict(status="STAGE_TIME_LIMIT_UNRUN")
    write(receipt, results)
    return results


def summary_menus(menus, used):
    return dict(reported=len(menus), observed_widths=dict(Counter(len(menu["candidates"]) for menu in menus.values())),
                smallest_support_sizes=dict(Counter(len(menu["candidates"][0]) for menu in menus.values()
                                                    if menu["candidates"])),
                unique=sum(menu["complete"] and len(menu["candidates"]) == 1 for menu in menus.values()),
                truncated=sum(not menu["complete"] for menu in menus.values()),
                unreported=len(used) - len(menus))


def grade(tag, decision, timing, exact_answer):
    result = dict(status=decision.get("status", timing["status"]), worker=timing,
                  observations=decision.get("paths"), clauses=decision.get("support_clauses"),
                  pre_backbone_cpu_seconds=decision.get("base_menus_cpu_seconds"))
    used = [str(x) for x in decision.get("used", []) if x]
    if not used:
        return result
    menus = {x: decision.get("menus", {})[x] for x in used if x in decision.get("menus", {})}
    exact = {x: decision.get("exact_six_menus", {})[x] for x in used if x in decision.get("exact_six_menus", {})}
    result.update(used_letters=len(used), menus=summary_menus(menus, used),
                  exact_six_menus=summary_menus(exact, used), exact_six_status=decision.get("exact_six_status"))
    if exact_answer is None:
        return result
    assert tag != SHUFFLE
    n = 83
    forced = set(decision["forced"]) if "forced" in decision else None
    rows = exact_answer["T"]
    by_letter = {}
    for x in used:
        letter = int(x)
        expected = [p for p, old in enumerate(rows[letter]) if old != p]
        assert len(expected) == 6
        found = menus.get(x, {"candidates": [], "complete": False})
        ranked = found["candidates"]
        possibilities = exact.get(x, {}).get("candidates", [])
        first = 1 + letter * n
        if forced is not None:
            on = [p for p in range(n) if first + p in forced]
            off = [p for p in range(n) if -(first + p) in forced]
            assert set(on) <= set(expected) and not set(off).intersection(expected)
        by_letter[x] = dict(updates=decision["frequencies"][x], candidates=len(ranked),
                            projection_exhausted=found["complete"], candidate_sizes=list(map(len, ranked)),
                            planted_support_in_menu=expected in ranked, exact_six_hit=expected in possibilities,
                            forced_on=on if forced is not None else None,
                            forced_off_count=len(off) if forced is not None else None)
    hits = sum(letter["planted_support_in_menu"] for letter in by_letter.values())
    result.update(hits=hits, exact_six_hits=sum(v["exact_six_hit"] for v in by_letter.values()),
                  letters=by_letter, qualifies=10 * hits >= 9 * len(used))
    return result


def support_panel(deadline):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    changed = expose_packets()
    tags = (*DEVELOPMENT, SHUFFLE)
    checkpoint("SUPPORT_PROTOCOL", status="FROZEN_BEFORE_MENUS", width=6, cards=83, reset_withheld=True,
               inputs={tag: pin(input_path(tag)) for tag in tags}, menu_cap=MENU_CAP, cpu_cap=CPU_CAP,
               selection="Fewest moved positions per projected row, ties in deterministic SAT order",
               counted_letters="Nonidentity letters applied at least once before a later observation",
               cutoff="At least 90% of planted used supports in eight candidates on at least three decks",
               short_gap=SHORT_GAP, reset_horizon=RESET_HORIZON, fixed_identity_letter=0,
               control_rule="Clear diffusion (no unique rows and >=90% truncated) or exact contradiction",
               shuffle=dict(source="w6-en", seed=SHUFFLE_SEED, changed=changed,
                            preserve="All ciphertext, readers, initial supplied letter and per-message letter counts"),
               code=[pin(ROOT / f"scripts/{name}.py") for name in
                     ("sp1809_run", "sp1809_panel", "sp1809_support", "sp1809_checks", "rp1598_clauses")])
    checks = run_workers(("soundness",), deadline, OUT / "SOUND_TIMING.json")["soundness"]
    soundness = read(output_path("soundness")) or {}
    checkpoint("SOUNDNESS", status=soundness.get("status", checks["status"]), worker=checks,
               toys=soundness.get("toys"), known_keys=soundness.get("known_keys"))
    if checks["status"] != "FINISHED" or soundness.get("status") != "PASS":
        checkpoint("STAGE1", status="STOP_SOUNDNESS", cases={})
        return
    timings = run_workers(tags, deadline, OUT / "SUPPORT_TIMINGS.json")
    decisions = {tag: read(output_path(tag)) or {} for tag in tags}
    checkpoint("MENU_SEAL", status="SEALED_BEFORE_GRADING",
               decisions={tag: pin(output_path(tag)) for tag in tags if decisions[tag]})
    refs = read(OUT / "STAGE0.json")["replays"]
    cases = {
        tag: grade(tag, decisions[tag], timings[tag],
                   read(ROOT / verify(refs[tag]["answer"])["path"]) if tag in DEVELOPMENT else None)
        for tag in tags
    }
    passes = sum(cases[tag].get("qualifies", False) for tag in DEVELOPMENT)
    control = cases[SHUFFLE]
    control_menus = control.get("menus", {})
    controlled = control["status"] == "UNSAT" or (control.get("status") == "COMPLETE"
                 and control_menus["unique"] == 0 and 10 * control_menus["truncated"] >= 9 * control["used_letters"])
    incomplete = any(timing["status"] != "FINISHED" for timing in timings.values())
    checkpoint("STAGE1", status="PASS" if passes >= 3 and controlled else ("CAPPED" if incomplete else "GATE_MISS"),
               cases=cases, support_gate_passes=passes, total_decks=len(DEVELOPMENT), control_pass=controlled)
