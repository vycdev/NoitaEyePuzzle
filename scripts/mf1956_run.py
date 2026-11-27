"""Checkpoint the opened Separator16 validation, ladder and optional replication."""
from importlib.metadata import version
from random import Random
import os
import shutil
import signal
import subprocess
import sys
import time

from cd1917_intake import encode
from fm1577_common import decrypt
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, task_info, utc, verify, write
from mf1956_intake import OUT, WORK

GIB = 1 << 30
LAUNCHER = WORK / "mf1956_limit"
BUILDS = ("mf1956_fixed.py", "mf1956_intake.py", "mf1956_model.py", "mf1956_run.py",
          "mf1956_toys.py", "mf1956_worker.py", "sh1723_limit.c")
PLANTS = ("EN1", "FI1")
FRESH = ("EN2", "FI2")
KINDS = ("plant", "W4", "L1249", "shuffle")
RUNG_CAPS = (("M8", 300), ("M4", 300), ("M0", 1200))
DISCLOSURE_SEED = 1956008327


def snapshot(label, **row):
    started = read(OUT / "START.json")
    now = awake()
    clock = dict(utc=utc(), awake_seconds=round(now - started["start_awake_clock_estimate"], 3),
                 awake_remaining=round(started["awake_deadline"] - now, 3),
                 free_bytes=shutil.disk_usage(ROOT).free)
    write(OUT / f"{label}.json", {**clock, **row})
    print(label, row.get("status"), clock["awake_seconds"], flush=True)
    return clock


def stage(label, stop=None):
    start = read(OUT / "START.json")
    free_disk()
    deadline = min(start["awake_deadline"], stop or float("inf"))
    if deadline <= awake():
        raise TimeoutError(f"Awake deadline reached before {label}")
    snapshot(f"{label}_START", status="RUNNING", deadline_awake=deadline)
    return deadline


def compile_guard():
    src = ROOT / "scripts/sh1723_limit.c"
    subprocess.run(["clang", "-O2", str(src), "-o", str(LAUNCHER)], check=True)
    subprocess.run(["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", str(src),
                    "-o", str(WORK / "mf1956_vm.dylib")], check=True)


def launch(args, log, wall_end, cpu_outer):
    free_disk()
    if awake() >= wall_end:
        raise TimeoutError("No awake time remains to start solver")
    cmd = [str(LAUNCHER), str(5 * GIB), str(cpu_outer), sys.executable, "-B",
           str(ROOT / "scripts/mf1956_worker.py"), *map(str, args)]
    with log.open("wb") as stream:
        process = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=process, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cpu_outer)


def run_batch(specs, deadline):
    """Only two direct solver children at once. Always collect both."""
    pending = list(specs)
    live = {}
    done = {}
    try:
        while pending or live:
            while len(live) < 2 and pending:
                tag, args, path, outer = pending.pop(0)
                live[tag] = launch(args, path, deadline, outer)
            for tag, child in list(live.items()):
                process = child["process"]
                problem = None
                pid, result, usage = os.wait4(process.pid, os.WNOHANG)
                if not pid:
                    rss, cpu, threads = task_info(process.pid)
                    child["peak"] = max(rss, child["peak"])
                    child["threads"] = max(threads, child["threads"])
                    if child["peak"] >= 5 * GIB:
                        problem = "MEMORY"
                    elif child["threads"] > 1:
                        problem = "WORKER_THREAD_LIMIT"
                    elif awake() >= deadline:
                        problem = "AWAKE_LIMIT"
                    elif shutil.disk_usage(ROOT).free < 6 * GIB:
                        problem = "DISK_FLOOR"
                    if not problem:
                        continue
                    process.kill()
                    pid, result, usage = os.wait4(process.pid, 0)
                process.returncode = os.waitstatus_to_exitcode(result)
                child.pop("process")
                done[tag] = dict(
                    returncode=process.returncode, watchdog=problem, reaped=True,
                    process_cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                    peak_rss_bytes=max(child["peak"], usage.ru_maxrss),
                    peak_sampled_threads=child["threads"], launch_utc=child["utc"],
                    finish_utc=utc(), awake_seconds=round(awake() - child["start"], 6),
                    preexec_cpu_ceiling=child["cpu_outer"], stdout=pin(child["stdout"]),
                )
                del live[tag]
            if awake() >= deadline:
                if pending:
                    for tag, *_ in pending:
                        done[tag] = dict(watchdog="AWAKE_LIMIT_BEFORE_START")
                    pending.clear()
            if live:
                time.sleep(.25)
    finally:
        for child in live.values():
            process = child["process"]
            process.kill()
            process.wait()
    return done


def create_case(rung, tag, kind):
    answer = read(WORK / f"{tag}-answer.json")
    old = read(WORK / f"{tag}-{kind}.json")
    row = answer["separator_row"]
    support = [i for i, x in enumerate(row) if i != x]
    label_seed = DISCLOSURE_SEED + sum((j + 1) * ord(c) for j, c in enumerate(tag))
    Random(label_seed).shuffle(support)
    count = len(row) if rung == "A" else int(rung[1:])
    supplied = range(len(row)) if rung == "A" else sorted(support[:count])
    directory = WORK / rung / f"{tag}-{kind}"
    directory.mkdir(parents=True, exist_ok=True)
    data = dict(n=old["n"], width=old["width"], sites=answer["sites"],
                move=[[d, row[d]] for d in supplied], ciphertext=old["ciphertext"])
    path = directory / "input.json"
    write(path, data)
    meta = dict(disclosure_seed=label_seed, supplied_move_entries=len(data["move"]),
                explicitly_given_move_arcs=data["move"], supplied_letters=0)
    return path, meta


def jobs(rung, pairs, mode, cap):
    result = {}
    specifications = []
    for tag, kind in pairs:
        label = f"{tag}-{kind}"
        if mode == "second":
            source, meta = create_case("M0", tag, kind)
            target = WORK / "M0-second" / label
            target.mkdir(parents=True, exist_ok=True)
            path = target / "input.json"
            shutil.copyfile(source, path)
            first = source.with_name("witnesses.json")
            write(path.with_name("blocked_replay.json"), read(first)[0]["plaintext"])
        else:
            path, meta = create_case(rung, tag, kind)
        status = path.with_name("status.json")
        result[label] = (tag, kind, path, status, meta)
        specifications.append((label, ("solve", path, status, mode, cap),
                               path.with_name("worker.log"), cap + 180))
    return result, specifications


def grade_witness(case, witness):
    n = case["n"]
    q, movement, plain = (witness[x] for x in ("q", "separator_row", "plaintext"))
    assert sorted(q) == sorted(movement) == list(range(n))
    assert len(set(case["sites"])) == len(case["sites"])
    assert sum(a != b for a, b in enumerate(movement)) == case["width"]
    assert all(movement[d] == s for d, s in case["move"])
    assert all(0 <= value < len(case["sites"]) for line in plain for value in line)
    rows = [list(range(n))] * (len(case["sites"]) - 1) + [movement]
    assert decrypt(case["ciphertext"], q, rows, case["sites"]) == plain
    assert encode(case["sites"], q, rows, plain) == case["ciphertext"]
    return len(plain)


def grade(case_info, processes, cap):
    rows = {}
    for label, (tag, kind, path, status_path, meta) in case_info.items():
        process = processes[label]
        stats = read(status_path) or {}
        witnesses_path = path.with_name("witnesses.json")
        witnesses = read(witnesses_path) or []
        case = read(path)
        for witness in witnesses:
            grade_witness(case, witness)
        start_cpu = stats.get("search_start_cpu")
        spent = stats.get("search_cpu_seconds")
        status = stats.get("status")
        if process.get("watchdog"):
            status = process["watchdog"]
        elif process.get("returncode") == -signal.SIGPROF and start_cpu is not None:
            status = "CAPPED"
            spent = round(process["process_cpu_seconds"] - start_cpu, 6)
        elif process.get("returncode") != 0 or status == "SEARCHING":
            status = "ERROR"
        correct = None
        exact_key = None
        blocks = path.with_name("blocked_replay.json")
        if witnesses and blocks.is_file():
            assert all(w["plaintext"] != read(blocks) for w in witnesses)
        if witnesses and kind == "plant":
            answer = read(WORK / f"{tag}-answer.json")
            selected = witnesses[0]
            correct = sum(a == b for s, t in zip(selected["plaintext"], answer["plaintext"], strict=True)
                          for a, b in zip(s, t, strict=True))
            exact_key = selected["q"] == answer["q"] and selected["separator_row"] == answer["separator_row"]
        length = sum(map(len, case["ciphertext"]))
        read_pass = correct is not None and correct * 100 >= 98 * length
        progress = {k: stats[k] for k in ("shape", "solver", "invalid_relaxed_candidates",
                                         "best_connected_physical_cells", "deepest_connected_clock",
                                         "private_vm_limit_bytes", "search_cpu_seconds",
                                         "build_cpu_seconds") if k in stats}
        model_pins = {}
        for name in ("domains.json", "cuts.txt", "blocked_replay.json", "status.json"):
            if path.with_name(name).is_file():
                model_pins[name] = pin(path.with_name(name))
        rows[label] = dict(
            **meta, status=status, case_type=kind, search_cpu_seconds=spent,
            budget_cpu_seconds=cap, process=process, progress=progress,
            input=pin(path), witness_count=len(witnesses), physical_cells=length,
            reencrypted_messages=len(case["ciphertext"]) if witnesses else 0,
            correct_characters=correct, exact_planted_key=exact_key, read=read_pass,
            equivalence_certified_differences=length - correct if read_pass else None,
            reported_scope="opened synthetic practice input",
            model_pins=model_pins,
            witnesses=pin(witnesses_path) if witnesses else None,
        )
    return rows


def archive_reads(case_info, rows, deadline):
    specs = []
    for label, (_, _, path, _, _) in case_info.items():
        if rows[label]["witness_count"]:
            files = ("clauses.gz", "cuts.txt", "export.log")
            target, cuts, log = (path.with_name(x) for x in files)
            specs.append((label, ("export", path, target, cuts), log, 180))
    finished = run_batch(specs, deadline)
    for label, process in finished.items():
        path = case_info[label][2].with_name("model.json")
        if process.get("returncode") != 0 or not path.is_file():
            raise RuntimeError(f"Model export failed for {label}: {process}")
        rows[label]["model_pins"]["model.json"] = pin(path)
        rows[label]["model_export"] = process
    return rows


def validate():
    intake_end = read(OUT / "INTAKE_CONTROLS.json")
    assert intake_end["status"] == "PASS"
    start = read(OUT / "START.json")
    stage_start = start["start_awake_clock_estimate"] + intake_end["finish"]["awake_seconds"]
    end = stage("STAGE1", stage_start + 4200)
    compile_guard()
    memory = run_batch([("memory", ("memory", OUT / "MEMORY.json"), WORK / "memory.log", 30)], end)
    assert memory["memory"]["returncode"] == 0 and read(OUT / "MEMORY.json")["status"] == "PASS"
    case_info, specs = jobs("A", [(tag, "plant") for tag in PLANTS], "count", 300)
    # Toy census and the first sized control overlap, each using one child.
    specs.insert(0, ("toys", ("toys", OUT / "TOYS.json"), WORK / "toys.log", 3500))
    finished = run_batch(specs, end)
    rows = grade(case_info, finished, 300)
    toys = read(OUT / "TOYS.json")
    ok = (finished["toys"].get("returncode") == 0 and toys["status"] == "PASS"
          and all(row["read"] and row["status"] == "EXHAUSTED"
                  and row["witness_count"] == 1 and row["correct_characters"] == 1027
                  for row in rows.values()))
    snapshot("RUNG_A", status="PASS" if ok else "FAIL", cases=rows)
    archive_reads(case_info, rows, end)
    snapshot("RUNG_A", status="PASS" if ok else "FAIL", cases=rows)
    snapshot("STAGE1", status="PASS" if ok else "FAIL", deadline_awake=end,
             toys=pin(OUT / "TOYS.json"), toy_process=finished["toys"], rung_A=pin(OUT / "RUNG_A.json"),
             start_basis=intake_end["finish"])
    return ok


def anatomy(rung, rows):
    out = {}
    for tag, row in rows.items():
        path = row["model_pins"].get("domains.json")
        if not path:
            continue
        domains = read(ROOT / path["path"])
        images = domains.pop("move_images")
        reset = domains.pop("reset_positions_by_glyph")
        encode_mask = lambda options: format(sum(1 << value for value in options), "x")
        out[tag] = dict(
            **domains,
            move_images_by_destination_hex=list(map(encode_mask, images)),
            reset_positions_by_glyph_hex=list(map(encode_mask, reset)),
            move_support_possible=[i for i, options in enumerate(images) if any(x != i for x in options)],
            move_support_forced=[i for i, options in enumerate(images) if i not in options],
            move_image_choices=sum(map(len, images)),
            reset_choice_count=sum(map(len, reset)), reset_singletons=sum(len(x) == 1 for x in reset),
            reset_range=[min(map(len, reset)), max(map(len, reset))],
            best_connected_physical_cells=row["progress"].get("best_connected_physical_cells"),
            deepest_connected_clock=row["progress"].get("deepest_connected_clock"),
        )
    snapshot("ANATOMY", rung=rung, status="SOUND_DOMAIN_SUPERSET",
             domain_encoding="Each hex mask sets bit p for retained position p", cases=out)


def pilot():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    end = stage("STAGE2", read(OUT / "START.json")["awake_deadline"] - 360)
    pairs = [(tag, kind) for kind in KINDS for tag in PLANTS]
    snapshot("PILOT_RULE", status="RECORDED",
             model="mf1956-v1", caps=dict(RUNG_CAPS), backend="CaDiCaL 1.9.5",
             python_sat=version("python-sat"), python=sys.version, platform=os.uname().machine,
             rule="First exact SAT witness. Both plants must read at least 98% with legal exact replay; "
                  "all six controls must produce zero legal keys. A candidate below threshold fails. "
                  "A cap with zero null witnesses is quiet, with feasibility unresolved.",
             pairs=pairs, source=[pin(ROOT / "scripts" / x) for x in BUILDS], disclosure_seed=DISCLOSURE_SEED)
    results = {}
    for rung, cap in RUNG_CAPS:
        rung_end = stage(f"RUNG_{rung}", end)
        info, specs = jobs(rung, pairs, "first", cap)
        finished = run_batch(specs, rung_end)
        rows = grade(info, finished, cap)
        archive_reads(info, rows, rung_end)
        ok = (all(rows[f"{tag}-plant"]["read"] for tag in PLANTS)
              and all(r["witness_count"] == 0 and r["status"] in ("KEYLESS", "CAPPED")
                      for r in rows.values() if r["case_type"] != "plant"))
        snapshot(f"RUNG_{rung}", status="PASS" if ok else "FAIL", cases=rows)
        results[rung] = pin(OUT / f"RUNG_{rung}.json")
        if not ok:
            anatomy(rung, rows)
            snapshot("STAGE2", status="FIRST_RUNG_FAILURE", stopped=rung, completed=results,
                     later_rungs=[r for r, _ in RUNG_CAPS if r not in results])
            return
    snapshot("STAGE2", status="PASS", completed=results, later_rungs=[])


def identifiability():
    m0 = read(OUT / "RUNG_M0.json")
    tags = [tag for tag in PLANTS if m0 and m0["cases"][f"{tag}-plant"]["read"]]
    if not tags:
        snapshot("STAGE3", status="GATED_NO_M0_READ")
        return
    end = stage("STAGE3", read(OUT / "START.json")["awake_deadline"] - 300)
    info, specs = jobs("M0", [(tag, "plant") for tag in tags], "second", 1200)
    rows = grade(info, run_batch(specs, end), 1200)
    archive_reads(info, rows, end)
    snapshot("STAGE3", status="COMPLETE", cases=rows)


def replicate():
    assert read(OUT / "RUNG_M0.json")["status"] == "PASS"
    frozen = OUT / "REPLICATION_FREEZE.json"
    plan = read(frozen)
    assert plan["status"] == "FROZEN" and plan["cases"] == list(FRESH)
    for spec in plan["solver"]:
        verify(spec)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--",
                                      str(frozen.relative_to(ROOT))], text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], check=True)
    end = stage("STAGE4", read(OUT / "START.json")["awake_deadline"] - 240)
    pairs = [(tag, kind) for kind in KINDS for tag in FRESH]
    info, specs = jobs("M0", pairs, "first", 1200)
    for label, item in info.items():
        verify(plan["inputs"][label], item[2])
    rows = grade(info, run_batch(specs, end), 1200)
    archive_reads(info, rows, end)
    ok = (all(rows[f"{tag}-plant"]["read"] for tag in FRESH)
          and all(r["witness_count"] == 0 and r["status"] in ("KEYLESS", "CAPPED")
                  for r in rows.values() if r["case_type"] != "plant"))
    snapshot("STAGE4", status="PASS" if ok else "FAIL", pushed_freeze=commit, cases=rows)


def freeze_replication():
    assert read(OUT / "RUNG_M0.json")["status"] == "PASS"
    plan = read(OUT / "PILOT_RULE.json")
    for spec in plan["source"]:
        verify(spec)
    info, _ = jobs("M0", [(tag, kind) for kind in KINDS for tag in FRESH], "first", 1200)
    snapshot("REPLICATION_FREEZE", status="FROZEN", version="mf1956-v1",
             cases=list(FRESH), nulls=list(KINDS[1:]), labelled_sites=True,
             supplied_move_entries=0, supplied_letters=0, budget_cpu_seconds=1200,
             solver=plan["source"], decision_rule=plan["rule"],
             memory_bytes=5 * GIB, max_workers=2,
             inputs={label: pin(item[2]) for label, item in info.items()},
             scope="Opened replication on the step 1941 practice decks")


def main():
    environment(WORK)
    interruptible()
    action = sys.argv[1]
    if action == "validate":
        if not validate():
            raise SystemExit(1)
    elif action == "pilot":
        pilot()
        identifiability()
        m0 = read(OUT / "RUNG_M0.json")
        if m0 is None or m0["status"] != "PASS":
            snapshot("STAGE4", status="GATED_BEFORE_REPLICATION")
    elif action == "replicate":
        replicate()
    elif action == "freeze-replication":
        freeze_replication()
    else:
        raise SystemExit(action)


if __name__ == "__main__":
    main()
