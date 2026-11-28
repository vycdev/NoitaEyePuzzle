"""Run and seal the size-blind panel before the 30-cell pattern panel."""

import argparse
from collections import deque
import os
import subprocess
import sys
import time

from pn2020_runtime import (BUILD, EXE, MODELS, OUT, ROOT, WORK, awake, begin, check, checkpoint,
                            co, configure_readers, deadline, free_disk, hard_deadline, pin,
                            read, replay_b_path, runtime, utc, verify, write)
from pn2020_sheets import (ORDER, TAGS, WORKER_ROOT, a_packet, build_a, build_b, freeze, frozen)
from dr2012_model import CELLS, make_key, replay
from jl1966_cases import score
from jl1966_run import receipt as join_receipt
from sz1996_practice import digest


def write_once(path, data):
    if path.exists():
        assert read(path) == data, f"Changed bytes for {path}"
    else:
        write(path, data)


def prepare(label, plan, cases, depth, budget, commit):
    is_b = label == "B"
    work = WORK / "worker-b" if is_b else WORKER_ROOT
    packets, paths = {}, {}
    for i, tag in enumerate(ORDER):
        case = cases[tag]
        directory = work / label / f"case-{i:02d}"
        directory.mkdir(parents=True, exist_ok=True)
        if is_b:
            path = directory / "input.txt"
            wire = co.wire(case["glyphs"], case["key"], budget, plan["B"]["worker_seeds"][tag])
            if path.exists():
                assert path.read_text() == wire
            else:
                path.write_text(wire)
        else:
            path = directory / "input.json"
            write_once(path, a_packet(case, depth))
        paths[tag] = path
        packets[tag] = dict(input=pin(path), glyph_sha256=digest(case["glyphs"]),
                            answer_commitment_sha256=digest(case))
    p = OUT / f"{label}_PACKETS.json"
    row = dict(status="SEALED_INPUTS", freeze_commit=commit, cases=packets)
    write_once(p, row)
    return paths, packets


def launch(tag, path, is_b, budget, journal):
    free_disk()
    check()
    output_path = path.with_name("output.txt" if is_b else "worker.log")
    log_path = path.with_name("worker.log")
    if is_b:
        argv = [str(EXE), *map(str, MODELS)]
    else:
        argv = [str(BUILD / "js2005-v1"), str(5 << 30), str(budget), sys.executable, "-B",
                str(WORKER_ROOT / "scripts/sb2005_worker.py"), str(path), str(BUILD), "first"]
    record = dict(launch_utc=utc(), launch_awake=awake(), input=pin(path))
    write(journal / f"{tag}.launch.json", record)
    with output_path.open("xb") as output:
        if is_b:
            with path.open("rb") as incoming, log_path.open("xb") as log:
                child = subprocess.Popen(argv, stdin=incoming, stdout=output, stderr=log, cwd=path.parent)
        else:
            child = subprocess.Popen(argv, stdout=output, stderr=subprocess.STDOUT, cwd=path.parent)
    return dict(process=child, started=record, peak_rss=0, threads=0,
                log=log_path, output=output_path)


def collect(child, stop=False):
    process = child["process"]
    pid, status, usage = os.wait4(process.pid, os.WNOHANG)
    problem = None
    if not pid:
        rss, _, threads = runtime.task_info(process.pid)
        child["peak_rss"] = max(child["peak_rss"], rss)
        child["threads"] = max(child["threads"], threads)
        if stop:
            problem = "CONTROLLER_INTERRUPTED"
        elif child["peak_rss"] >= 5 << 30:
            problem = "MEMORY"
        elif child["threads"] > 1:
            problem = "WORKER_THREAD_LIMIT"
        elif awake() >= deadline() + 2:
            problem = "AWAKE_LIMIT"
        if not problem:
            return None
        process.kill()
        _, status, usage = os.wait4(process.pid, 0)
    process.returncode = os.waitstatus_to_exitcode(status)
    return dict(returncode=process.returncode, watchdog=problem, reaped=True,
                process_cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                peak_rss_bytes=max(child["peak_rss"], usage.ru_maxrss),
                peak_sampled_threads=child["threads"], launch_utc=child["started"]["launch_utc"],
                finish_utc=utc(), awake_seconds=round(awake() - child["started"]["launch_awake"], 6),
                stdout=pin(child["log"]), output=pin(child["output"]))


def solve(label, paths, budget, packets):
    journal = WORK / "controller" / label
    journal.mkdir(parents=True, exist_ok=True)
    pending, active, done = deque(), {}, {}
    for tag in ORDER:
        row = read(journal / f"{tag}.done.json")
        if row is not None:
            done[tag] = row
        elif (journal / f"{tag}.launch.json").exists():
            # A new controller cannot reap an abandoned process. Keep the attempt
            # and its surviving files outside gate credit.
            done[tag] = dict(watchdog="INTERRUPTED_AFTER_LAUNCH", reaped=False)
        else:
            pending.append(tag)

    def complete(tag, result):
        done[tag] = result
        write(journal / f"{tag}.done.json", result)
        print(f"{label} {tag} finished, CPU {result.get('process_cpu_seconds', 'unavailable')}", flush=True)

    try:
        while pending or active:
            while len(active) < 2 and pending and awake() < deadline():
                tag = pending.popleft()
                active[tag] = launch(tag, paths[tag], label == "B", budget, journal)
            for tag, child in list(active.items()):
                result = collect(child)
                if result is not None:
                    del active[tag]
                    complete(tag, result)
            if awake() >= deadline() and pending:
                for tag in pending:
                    complete(tag, dict(watchdog="AWAKE_LIMIT_BEFORE_START", reaped=False))
                pending.clear()
            if active:
                time.sleep(0.5)
    finally:
        for tag, child in active.items():
            complete(tag, collect(child, stop=True))

    for tag, path in paths.items():
        pins = {}
        names = ("output.txt", "worker.log") if label == "B" else (
            "status.json", "first_key_cpu.json", "witnesses.json", "worker.log")
        for name in names:
            item = path.with_name(name)
            if item.is_file():
                pins[name] = pin(item)
        packets[tag].update(process=done[tag], outputs=pins)
    checkpoint(f"{label}_SEAL", "OUTPUTS_SEALED_BEFORE_ANSWERS", cases=packets)


def load_seal(label, packets):
    seal = read(OUT / f"{label}_SEAL.json")
    assert seal["status"] == "OUTPUTS_SEALED_BEFORE_ANSWERS"
    rows = seal["cases"]
    assert set(rows) == set(ORDER)
    for tag, row in rows.items():
        assert all(row[field] == value for field, value in packets[tag].items())
        for item in row["outputs"].values():
            verify(item)
    return rows


def a_grade(case, tag, path, process, evaluator, cap):
    row = join_receipt(path, process, cap)
    first = read(path.with_name("first_key_cpu.json"))
    row.update(role=case["role"], first_key_cpu_seconds=first, legal_keys=row["witness_count"],
               read=False, planted_size=16 if case["role"] == "plant" else None)
    if row["witness_count"]:
        assert row["witness_count"] == 1
        found = read(ROOT / row["witnesses"]["path"])[0]
        recovered = make_key(found["q"], 1, found["sites"], found["separator_row"])
        replay(recovered, found["plaintext"], case["glyphs"])
        row["recovered_size"] = 16
    if case["role"] != "plant":
        row["control"] = {k: v for k, v in case["control"].items() if k != "generator_rows"}
        return row

    truth = case["answer"]
    replay(make_key(truth["q"], 1, truth["sites"], truth["separator_row"]),
           truth["plaintext"], case["glyphs"])
    score(row, tag, evaluator, threshold=98)
    row["read"] = bool(row["read"] and row["status"] in {"KEY", "CAPPED"} and
                       first is not None and first <= cap)
    if row["witness_count"]:
        names = row["naming_map"]
        plain = [[names[a] for a in line] for line in found["plaintext"]]
        sites = recovered["sites"][:]
        for a, b in names.items():
            sites[b] = recovered["sites"][a]
        named_key = {**recovered, "sites": sites}
        replay(named_key, plain, case["glyphs"])
        correct, differences = co.agreement(plain, truth["plaintext"])
        assert correct == row["correct_characters"] and len(differences) == row["certified_differences"]
        row["difference_positions"] = differences
        selected = evaluator / f"{tag}-selected.json"
        write_once(selected, dict(key=named_key, plaintext=plain))
        row["selected"] = pin(selected)
    return row


def b_grade(case, path, process, evaluator, tag, cap):
    if process["returncode"]:
        return dict(status="ERROR", role=case["role"], read=False, legal_keys=0)
    out = path.with_name("output.txt")
    selected = evaluator / f"{tag}-selected.json"
    row = replay_b_path(case, out, cap, selected)
    if row["awake_cap"] and row["cpu_s"] < cap and row["prelude_spaces"]:
        status = "AWAKE_LIMIT"
    elif row["legal_keys"]:
        status = "KEY"
    elif not row["prelude_spaces"]:
        status = "KEYLESS"
    else:
        assert row["cpu_s"] >= cap
        status = "CAPPED"
    row.update(role=case["role"], status=status)
    row.setdefault("read", False)
    if case["role"] != "plant":
        matching = case["matching"]
        row["control"] = {key: matching[key] for key in
                          ("attempts", "completion_nodes", "shuffle_attempts") if key in matching}
    return row


def grade(label, cases, paths, seal, budget, depth, commit):
    evaluator = WORK / "evaluator" / label
    evaluator.mkdir(parents=True, exist_ok=True)
    rows = {}
    for tag, case in cases.items():
        packet = seal[tag]
        assert digest(case) == packet["answer_commitment_sha256"]
        answer = evaluator / f"{tag}-full.json"
        write_once(answer, case)
        process = packet["process"]
        base = dict(answer=pin(answer), process=process, role=case["role"])
        if case["role"] == "plant":
            base["source"] = case["source"]
            if label == "B":
                base["planted_size"] = sum(i != j for i, j in enumerate(case["key"]["row"]))
            else:
                base["planted_size"] = 16
        if process.get("watchdog"):
            rows[tag] = dict(**base, status=process["watchdog"], legal_keys=None, read=False)
            continue
        try:
            if label == "B":
                row = b_grade(case, paths[tag], process, evaluator, tag, budget)
            else:
                if case["role"] == "plant":
                    write_once(evaluator / f"{tag}-answer.json", case["answer"])
                row = a_grade(case, tag, paths[tag], process, evaluator, budget)
        except (AssertionError, KeyError, ValueError, TypeError, OSError) as error:
            row = dict(status="GRADE_ERROR", error=f"{type(error).__name__}: {error}",
                       legal_keys=None, read=False)
        rows[tag] = base | row
    plants = [rows[tag] for tag in TAGS]
    controls = [row for row in rows.values() if row["role"] != "plant"]
    reads = sum(row["read"] for row in plants)
    control_keys = sum(bool(row["legal_keys"]) for row in controls)
    complete = all(row["status"] in {"KEY", "KEYLESS", "CAPPED"} for row in rows.values())
    status = ("INFORMATION" if label == "A27" else
              "PASS" if reads >= 3 and control_keys == 0 else "FAIL") if complete else "INCOMPLETE"
    return checkpoint(label, status, freeze_commit=commit, pattern_cells_per_body=depth,
                      budget_cpu_seconds=budget, reads=reads, plants=4, controls=2,
                      controls_with_legal_keys=control_keys, complete=complete, rows=rows,
                      native_and_launcher_cpu_seconds=round(sum(
                          row["process"].get("process_cpu_seconds", 0) for row in rows.values()), 6))


def panel(label, plan, commit):
    result = read(OUT / f"{label}.json")
    if result is not None:
        return result
    begin(label)
    is_b = label == "B"
    spec = plan["B"] if is_b else plan["A"]
    depth = 0 if is_b else plan["optional"]["pattern_cells_per_body"] if label == "A27" else 30
    budget = spec["cpu_seconds"]
    if label == "A27":
        # Use the same answers and exact control ciphertexts after the A seal.
        cases = {tag: read(WORK / "evaluator/A" / f"{tag}-full.json") for tag in ORDER}
    else:
        cases = build_b(plan) if is_b else build_a(plan)
    paths, packets = prepare(label, plan, cases, depth, budget, commit)
    if not (OUT / f"{label}_SEAL.json").exists():
        solve(label, paths, budget, {tag: row.copy() for tag, row in packets.items()})
    sealed = load_seal(label, packets)
    return grade(label, cases, paths, sealed, budget, depth, commit)


def run():
    plan, commit = frozen()
    configure_readers()
    for label in ("B", "A"):
        try:
            panel(label, plan, commit)
        except (AssertionError, KeyError, ValueError, TimeoutError, RuntimeError, OSError) as error:
            checkpoint(label, "INCOMPLETE", blocker=f"{type(error).__name__}: {error}", freeze_commit=commit)
    a = read(OUT / "A.json")
    try:
        if (OUT / "A27.json").exists():
            return
        elif a["status"] == "PASS" and ((OUT / "A27_PACKETS.json").exists() or
                                        hard_deadline() - awake() >= 2400):
            panel("A27", plan, commit)
        else:
            reason = "The 30-cell gate did not pass" if a["status"] != "PASS" else "Under 40 awake minutes remained"
            checkpoint("A27", "GATED", reason=reason)
    except (AssertionError, KeyError, ValueError, TimeoutError, RuntimeError, OSError) as error:
        checkpoint("A27", "INCOMPLETE", blocker=f"{type(error).__name__}: {error}", freeze_commit=commit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    args = parser.parse_args()
    runtime.interruptible()
    {"freeze": freeze, "run": run}[args.action]()
