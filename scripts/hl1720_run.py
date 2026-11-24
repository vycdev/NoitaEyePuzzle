"""Checkpoint and supervise the opened 83-card hidden-letter practice run."""

from collections import deque
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/hidden83_1720_20261124"
WORK = ROOT / "generated/hidden83_1720"
OLD = ROOT / "results/sealed83_1716_20261124"
OLD_WORK = ROOT / "generated/sealed83_1716"
SCHEDULE = ROOT / "results/multistart43_1705_20261123/FREEZE.json"
LANGUAGES = ("hidden-en", "hidden-fi")
PILOTS = (1, 2)
RESERVE = 75 * 60


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    record = dict(utc=utc(), remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{label}.json", record)
    print(label, record.get("status"), record["remaining_awake_seconds"], flush=True)
    return record


def begin(label):
    assert remaining() > 0
    return checkpoint(label + "_START", status="RUNNING", free_bytes=free_disk())


def checked(spec):
    return ROOT / verify(spec)["path"]


def filename(tag, index, suffix):
    return WORK / f"hl1720_{tag}-start{index:02d}.{suffix}"


def stage0():
    from nj1606_common import check_packet, replay
    from sd1716_packets import SOURCES, plant
    from ss1686_moves import prefix_hits

    begin("STAGE0")
    sealed = read(OLD / "STAGE2_DECISIONS.json")["cases"]["en0"]
    packet_pin, witness_pin = sealed["inputs"][0], sealed["decision"]["witness"]
    first = replay(read(checked(packet_pin)), read(checked(witness_pin)), "L1249")
    prior = read(OLD / "STAGE0.json")["replays"]["83-en"]
    archive_witness = checked(prior["witness"])
    archive = replay(read(checked(prior["packet"])), read(archive_witness), "L1249")
    source_seed, key_seed = 1720000000, 1720000083
    fresh, key = plant("1720-control", SOURCES["hidden-en"], source_seed, key_seed, hidden=True)
    assert sum(x is not None for line in fresh["crib"] for x in line) == 960
    control = replay(fresh, key, "L1249")
    control_packet = WORK / "hl1720_control.packet.json"
    write(control_packet, fresh)
    control_key = WORK / "hl1720_control.key.json"
    write(control_key, key)
    archived = {row["path"]: row for row in read(OLD / "RETENTION.json")["key_files"]}
    intake_path = OLD_WORK / "sd1716_STAGE3.inputs.json"
    verify(archived[str(intake_path.relative_to(ROOT))])
    intake = read(intake_path)
    recorded = read(OLD / "STAGE3_SELECTION.json")["cases"]
    timings = read(OLD / "STAGE3_TIMINGS.json")
    cases, reused = {}, {}
    for tag in LANGUAGES:
        specs = intake["inputs"][tag]
        packet = read(checked(specs["packet"]))
        check_packet(packet, 83)
        assert sum(x is not None for line in packet["crib"] for x in line) == 960
        assert read(checked(specs["root"]))["root_consistent"]
        answer = intake["evaluator_commitments"][tag]
        assert replay(packet, read(checked(answer)), "L1249")["messages"] == 9
        cases[tag] = specs | {"answer": answer}
        reuse = {}
        for row in recorded[tag]["selection"]["scores"]:
            index = row["index"]
            proposal = checked(row["candidate"])
            weight = archived[str(proposal.with_suffix(".npz").relative_to(ROOT))]
            checked(weight)
            assert prefix_hits(packet, read(proposal)) == row["hits"]
            reuse[index] = dict(proposal=row["candidate"], soft=weight,
                                cpu_seconds=timings[f"{tag}-start{index:02d}"]["cpu_seconds"])
        reused[tag] = reuse
    assert [len(reused[tag]) for tag in LANGUAGES] == [1, 3]
    ranking = next(row for row in read(OLD / "FREEZE.json")["assets"] if row["path"].endswith("/rank.dylib"))
    checked(ranking)
    checkpoint("STAGE0", status="PASS", sealed=first | {"packet": packet_pin, "witness": witness_pin},
               archive=archive | {"packet": prior["packet"], "witness": prior["witness"]},
               fresh=control | dict(packet=pin(control_packet), key=pin(control_key), supplied=960,
                                    source=pin(SOURCES["hidden-en"]), source_seed=source_seed,
                                    seed_used=key["source_seed"], key_seed=key_seed),
               intake=pin(intake_path), cases=cases, reused=reused,
               schedule=pin(SCHEDULE), ranking=ranking)


def supervise(label, jobs, end, *, entry="hl1720_worker.py", wall_cap=None):
    queue = deque(jobs)
    active, results = {}, {}
    receipt = OUT / f"{label}_TIMINGS.json"
    if receipt.exists():
        results = read(receipt)

    def reap():
        for name, child in list(active.items()):
            stop = "stage_deadline" if awake() >= end else None
            if child.peak_threads > 1:
                stop = "thread_limit"
            if child.cpu is not None and child.cpu >= child.cpu_cap:
                stop = "cpu"
            result = child.poll(stop)
            if result is None:
                continue
            if result["returncode"] == -signal.SIGPROF and result["watchdog"] is None:
                result["watchdog"] = "cpu"
            result.update(log=pin(child.log), cap_cpu_seconds=child.cpu_cap)
            results[name] = result
            del active[name]
            write(receipt, results)
            print(name, result["returncode"], result["watchdog"],
                  round(result["cpu_seconds"], 2), round(result["awake_seconds"], 2), flush=True)

    try:
        while active or (queue and awake() < end - 1):
            while queue and len(active) < 2 and awake() < end - 1:
                name, args, cap = queue.popleft()
                if name in results:
                    continue
                log = WORK / f"hl1720_{name}.log"
                if log.exists():
                    log.rename(log.with_suffix(f".interrupted-{time.time_ns()}.log"))
                child = Child(entry, args, log, wall_cap or max(1, end - awake()))
                child.cpu_cap = cap
                active[name] = child
            reap()
            if active:
                time.sleep(.2)
    finally:
        for child in active.values():
            child.poll("interrupted")
    return results


def input_paths(tag):
    case = read(OUT / "STAGE0.json")["cases"][tag]
    return tuple(checked(case[k]) for k in ("packet", "root"))


def jobs(tag, indices, cap, pilot=False):
    packet, root = input_paths(tag)
    for index in indices:
        name = f"{tag}-start{index:02d}"
        yield name, (packet, root, SCHEDULE, filename(tag, index, "json"), index, cap,
                     "pilot" if pilot else "frozen"), cap


def completed(timing):
    return timing is not None and timing["returncode"] == 0 and timing["watchdog"] is None


def new_candidate(tag, index):
    proposal = filename(tag, index, "json")
    return dict(proposal=pin(proposal), soft=pin(proposal.with_suffix(".npz")))


def pilot():
    from sd1716_run import oracle

    begin("STAGE1")
    end = awake() + min(3600, remaining() - RESERVE)
    timings = supervise("STAGE1", jobs("hidden-en", PILOTS, 1200, pilot=True), end)
    packet, _ = input_paths("hidden-en")
    answer = read(OUT / "STAGE0.json")["cases"]["hidden-en"]["answer"]
    rows = {}
    for index in PILOTS:
        name = f"hidden-en-start{index:02d}"
        row = rows[name] = dict(timing=timings[name], progress=[])
        for line in (WORK / f"hl1720_{name}.log").read_text().splitlines():
            if line.startswith("PROGRESS "):
                iteration, best, stamp, cost, hits = line.split()[1:]
                row["progress"].append(dict(iteration=int(iteration), best_iteration=int(best),
                                            cpu_seconds=float(stamp), sample_cpu_seconds=float(cost),
                                            supplied_replay=int(hits)))
        if completed(timings[name]):
            grade = oracle("hidden-en", packet, new_candidate("hidden-en", index), answer)
            row["oracle"] = grade
            row["progress"].append(dict(iteration=160, phase="published", supplied_replay=grade["supplied_replay"],
                                        cpu_seconds=timings[name]["cpu_seconds"]))
    checkpoint("STAGE1", status="PILOT_COMPLETE", cases=rows)



def git(*args, capture=False, check=True):
    return subprocess.run(("git", *args), cwd=ROOT, text=True,
                          capture_output=capture, check=check, timeout=90)


def publish(title, paths):
    git("add", "--", *(str(path) for path in paths))
    subprocess.run((sys.executable, "-B", "scripts/check_artifact_budget.py"),
                   cwd=ROOT, check=True, timeout=60)
    git("commit", "-m", title)
    for attempt in range(4):
        pushed = git("push", "origin", "main", capture=True, check=False)
        if pushed.returncode == 0:
            print(pushed.stderr, flush=True)
            return git("rev-parse", "HEAD", capture=True).stdout.strip()
        print(pushed.stderr, flush=True)
        if attempt < 3:
            git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Could not publish the local commit after four pushes")


def freeze():
    from hl1720_read import pinned_assets

    pilots = read(OUT / "STAGE1.json")["cases"]
    timers = [row["timing"] for row in pilots.values()]
    good = [row["cpu_seconds"] for row in timers if completed(row)]
    # Allow for more expensive bridge starts. The measured wall/CPU ratio
    # already reflects two jobs competing with the other lanes.
    cpu_cap = min(720, 30 * math.ceil(2 * max(good) / 30)) if len(good) == 2 else 720
    wall_per_cpu = max(row["awake_seconds"] / row["cpu_seconds"] for row in timers)
    wall_per_wave = math.ceil(cpu_cap * max(1, wall_per_cpu)) + 10
    reused = read(OUT / "STAGE0.json")["reused"]
    assert all(completed(row) or row["watchdog"] == "cpu" for row in timers)
    schedule = {tag: [i for i in range(16) if str(i) not in reused[tag]
                      and (tag != "hidden-en" or i not in PILOTS)]
                for tag in LANGUAGES}
    assert sum(map(len, schedule.values())) == 26
    upstream = dict(proposal="9a573a639", reading="1ad5cb356", rerank_v2="29ac2f62b")
    windows = {tag: math.ceil(len(indices) / 2) * wall_per_wave
               for tag, indices in schedule.items()}
    for row in pilots.values():
        if completed(row["timing"]):
            assert row["progress"][-2]["supplied_replay"] == row["oracle"]["supplied_replay"]
    checkpoint("FREEZE", status="FROZEN_BEFORE_STAGE2", pilot=pin(OUT / "STAGE1.json"),
               precheck=pin(OUT / "STAGE0.json"), upstream_revisions=upstream,
               read_assets=pinned_assets(),
               code=[pin(ROOT / "scripts" / f"hl1720_{name}.py")
                     for name in ("run", "worker", "read")],
               cpu_cap_seconds=cpu_cap, wall_per_cpu=wall_per_cpu,
               wall_per_wave_seconds=wall_per_wave, forecast_awake_seconds=windows,
               reserve_awake_seconds=RESERVE, schedule=schedule, workers=2,
               budget_rule="Twice the slower pilot CPU time, rounded up to 30 seconds and capped at 720; 720 if either pilot caps.",
               order_rule="Ascend original start indices for English; start Finnish after all English jobs are reaped only if its pilot-based forecast plus 75 minutes still fit.",
               commands=["~/eyeloop/venv/bin/python -B scripts/hl1720_run.py " + step
                         for step in ("pilot", "freeze", "stage2", "stage3")],
               selection_rule="Highest independently replayed supplied count, lowest surrogate loss, then smallest start index.",
               read_rule="At most 12 wrong used rows. Per eligible case, 1200 awake seconds total: 400 engine, 340 exact repair, 60 v2 on a cap, then up to 160 engine and 220 repair if v2 improves supplied replay. A legal nine-message replay and at least 98% correct with certified equivalent residuals counts.",
               far_rule="If both selected proposals exceed the row threshold, report frozen v2 full-menu ranks from the unmodified selected proposals; report reset ranks using their glyph paths and root domains.")
    revision = publish("Freeze the hidden-letter 83-card CPU budget",
                       [OUT / name for name in ("START.json", "STAGE0_START.json", "STAGE0.json",
                                               "STAGE1_START.json", "STAGE1.json", "STAGE1_TIMINGS.json",
                                               "FREEZE.json")]
                       + [ROOT / ".gitignore"]
                       + [ROOT / "scripts" / f"hl1720_{name}.py" for name in ("run", "worker", "read")])
    checkpoint("FREEZE_PUSH", status="PUBLISHED", revision=revision)


def select(tag, timings):
    from ss1686_moves import prefix_hits

    precheck = read(OUT / "STAGE0.json")
    packet = read(input_paths(tag)[0])
    reused = precheck["reused"][tag]
    starts = {}
    for i in range(16):
        name = f"{tag}-start{i:02d}"
        timing = timings.get(name)
        case = reused.get(str(i))
        if case is not None:
            source = "1716"
        elif completed(timing):
            source = "pilot" if tag == "hidden-en" and i in PILOTS else "frozen"
            case = new_candidate(tag, i) | {"cpu_seconds": timing["cpu_seconds"]}
        else:
            starts[i] = dict(index=i, status="UNSCHEDULED" if timing is None else
                             timing["watchdog"] or "ERROR", timing=timing)
            continue
        guess = read(checked(case["proposal"]))
        hits = prefix_hits(packet, guess)
        assert hits == guess["prefix_hits"]
        starts[i] = case | dict(index=i, status="FINISHED", source=source, hits=hits,
                                loss=guess["stats"]["best_surrogate_loss"])
    finished = [row for row in starts.values() if row["status"] == "FINISHED"]
    best = min(finished, key=lambda row: (-row["hits"], row["loss"], row["index"]))
    selected = WORK / f"hl1720_{tag}.selected.json"
    for key, target in (("proposal", selected), ("soft", selected.with_suffix(".npz"))):
        shutil.copyfile(checked(best[key]), target)
    return dict(finished=len(finished), chosen=best["index"], starts=starts,
                proposal=pin(selected), soft=pin(selected.with_suffix(".npz")))


def stage2():
    from sd1716_run import oracle

    freeze_pin = read(OUT / "FREEZE_PUSH.json")
    assert freeze_pin["status"] == "PUBLISHED"
    git("merge-base", "--is-ancestor", freeze_pin["revision"], "origin/main")
    frozen = read(OUT / "FREEZE.json")
    for receipt in frozen["code"]:
        checked(receipt)
    begin("STAGE2")
    deadline = awake() + remaining() - RESERVE
    cap = frozen["cpu_cap_seconds"]
    timings = read(OUT / "STAGE1_TIMINGS.json") | supervise(
        "STAGE2_EN", jobs("hidden-en", frozen["schedule"]["hidden-en"], cap), deadline)
    needed = frozen["forecast_awake_seconds"]["hidden-fi"]
    prior_admission = read(OUT / "FINNISH_ADMISSION.json")
    if prior_admission is None:
        admitted = deadline - awake() >= needed
        checkpoint("FINNISH_ADMISSION", status="ADMITTED" if admitted else "TIME_LIMIT",
                   forecast_awake_seconds=needed, required_reserve_seconds=RESERVE,
                   english_finished=sum(completed(timings.get(f"hidden-en-start{i:02d}"))
                                        for i in frozen["schedule"]["hidden-en"]))
    else:
        admitted = prior_admission["status"] == "ADMITTED"
    if admitted:
        timings.update(supervise("STAGE2_FI", jobs("hidden-fi", frozen["schedule"]["hidden-fi"], cap), deadline))
    selections = {tag: select(tag, timings) for tag in LANGUAGES}
    checkpoint("STAGE2_SELECTION", status="SELECTED_BEFORE_ORACLE", cases=selections)
    answers = read(OUT / "STAGE0.json")["cases"]
    comparison = {}
    started = time.process_time()
    for tag, selected in selections.items():
        packet = input_paths(tag)[0]
        scores = {}
        for i, row in selected["starts"].items():
            if row["status"] != "FINISHED":
                scores[i] = row
                continue
            audit = oracle(tag, packet, row, answers[tag]["answer"])
            count = sum(x["used_supplied"] and x["stored_rank"] is not None
                        for x in audit["candidate_ranks"].values())
            scores[i] = row | audit | {"stored_used_rows": count}
        comparison[tag] = dict(finished=selected["finished"], chosen=selected["chosen"],
                               selected=scores[selected["chosen"]], starts=scores)
    eligible = [tag for tag, case in comparison.items() if case["selected"]["wrong_used_rows"] <= 12]
    checkpoint("STAGE2", status="COMPLETE" if all(r["finished"] == 16 for r in comparison.values())
               else "SCHEDULE_BOUNDED", cases=comparison, eligible=eligible,
               selection=pin(OUT / "STAGE2_SELECTION.json"),
               oracle_cpu_seconds=round(time.process_time() - started, 6))



def stage3():
    from hl1720_read import ASSETS, attempt, oracle
    from nj1606_common import grade

    begin("STAGE3")
    frozen = read(OUT / "FREEZE.json")
    checked(frozen["read_assets"]["rank.dylib"])
    stage = read(OUT / "STAGE2.json")
    selection = read(OUT / "STAGE2_SELECTION.json")["cases"]
    intake = read(OUT / "STAGE0.json")["cases"]
    cases = {}
    started = time.process_time()
    for tag in stage["eligible"] or LANGUAGES:
        pair = input_paths(tag)
        if stage["eligible"]:
            row = attempt(tag, pair, selection[tag])
            if row["witness"] is not None:
                score = grade(read(pair[0]), read(checked(intake[tag]["answer"])),
                              read(checked(row["witness"])), "L1249")
                row["score"] = score
                row["qualifies"] = 100 * score["correct"] >= 98 * score["total"] and (
                    score["ciphertext_equivalent"] and score["messages"] == 9)
            else:
                row["qualifies"] = False
        else:
            row = oracle(tag, pair, selection[tag], intake[tag]["answer"],
                         stage["cases"][tag]["selected"], ASSETS / "rank.dylib")
        cases[tag] = row
        checkpoint("STAGE3_PROGRESS", status="ONE_CASE_CHECKPOINT", cases=cases)
    checkpoint("STAGE3", status="READ_ATTEMPT" if stage["eligible"] else "RANK_AUDIT",
               qualifying_reads=sum(case.get("qualifies", False) for case in cases.values()),
               cases=cases, controller_cpu_seconds=round(time.process_time() - started, 6))


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    action = sys.argv[1]
    if action == "pilot":
        try:
            stage0()
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", error=str(error))
            raise
        pilot()
    else:
        globals()[action]()
