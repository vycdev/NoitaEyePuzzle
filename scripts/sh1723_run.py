"""Freeze, draw, run and grade the two-session 83-card practice panel."""

import argparse
from collections import deque
import fcntl
import math
import os
from pathlib import Path
import secrets
import shutil
import signal
import stat
import subprocess
import sys
import time

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from hl1720_run import git, publish
from sh1723_worker import ASSETS, WORK

OUT = ROOT / "results/sealedhidden83_1723_20261124"
PRIOR = ROOT / "results/sealedhidden83_1721_20261124"
SESSION_SECONDS = 14400
CLOSEOUT = 1800
PROPOSAL_CPU = 420
READ_CPU = 1500
PHASE_CAPS = (("repair", 360), ("v2", 60), ("repair_v2", 360), ("engine", READ_CPU))
ORDER = ("fi-shuffle", "en0", "fi0", "en-shuffle", "en1", "fi1")
PLANTS = tuple(tag for tag in ORDER if not tag.endswith("-shuffle"))
SHUFFLES = tuple(tag for tag in ORDER if tag.endswith("-shuffle"))
VAULT = WORK / "evaluator"
SOLVER = WORK / "solver"
SCHEDULE = ROOT / "results/multistart43_1705_20261123/FREEZE.json"
LAUNCHER = ASSETS / "sh1723_limit"
FORECAST = PRIOR / "STAGE1_FORECAST.json"


def current_clock(session):
    return read(OUT / ("START.json" if session == 1 else "SESSION2_START.json"))


def deadline(session):
    return current_clock(session)["start_awake"] + SESSION_SECONDS


def checkpoint(label, session, **fields):
    record = dict(utc=utc(), session=session, remaining_awake_seconds=round(deadline(session) - awake(), 3), **fields)
    write(OUT / f"{label}.json", record)
    print(label, record.get("status"), record["remaining_awake_seconds"], flush=True)
    return record


def checked(spec):
    return ROOT / verify(spec)["path"]


def published(path):
    relative = path.relative_to(ROOT)
    commit = git("log", "-1", "--format=%H", "origin/main", "--", str(relative), capture=True).stdout.strip()
    if not commit:
        raise RuntimeError(f"Missing pushed receipt {relative}")
    remote = git("show", f"{commit}:{relative}", capture=True).stdout.encode()
    if remote != path.read_bytes():
        raise RuntimeError(f"Local receipt differs from pushed {relative}")
    return commit


def lock_check(commitments):
    for spec in commitments.values():
        path = ROOT / spec["path"]
        assert stat.S_IMODE(path.stat().st_mode) == 0 and path.stat().st_size == spec["bytes"]
        assert not os.access(path, os.R_OK)


def draw(freeze):
    from ch1704_inputs import audit_domains
    from cl1466_engine import load_case
    from h43_1607_packets import shuffle_checks
    from nj1606_common import CUTS_960, check_packet, protected_positions, replay, shuffle
    from sd1716_packets import plant
    from sc1409_replay_io import text_hash
    import ws1709_worker

    VAULT.mkdir(mode=0o700, exist_ok=True)
    protected = protected_positions()
    assert len(protected) == 185
    ws1709_worker.NATIVE = ASSETS / "ws1709_root.dylib"
    commitments, inputs, checks, seen = {}, {}, {}, set()

    def export(tag, packet):
        check_packet(packet, 83)
        assert tuple(sum(x is not None for x in body) for body in packet["crib"]) == CUTS_960
        packet_path, root_path = (SOLVER / f"{tag}.{kind}.json" for kind in ("packet", "root"))
        write(packet_path, packet)
        ws1709_worker.export_root(packet_path, root_path)
        inputs[tag] = dict(packet=pin(packet_path), root=pin(root_path))
        return packet_path, read(root_path)

    for tag in PLANTS:
        language = tag[:2]
        packet, key = plant(tag, checked(freeze["sources"][language]), secrets.randbits(63),
                            secrets.randbits(64), hidden=True)
        text = text_hash(key["plaintext"])
        assert text not in seen
        seen.add(text)
        packet_path, root = export(tag, packet)
        assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
        checks[tag] = dict(root_masks=audit_domains(load_case(packet_path), root, key),
                           roundtrip=replay(packet, key, "L1249"))
        answer = VAULT / f"{tag}.answer.json"
        assert not answer.exists()
        write(answer, key)
        commitments[tag] = pin(answer)
        answer.chmod(0)
        if tag.endswith("0"):
            control = language + "-shuffle"
            seed = secrets.randbits(64)
            null, evidence = shuffle(packet, CUTS_960, protected, seed)
            changed = shuffle_checks(packet, null, CUTS_960, protected, evidence)
            _, null_root = export(control, null)
            assert null_root == root, "Only the hidden suffix differs"
            checks[control] = dict(seed=seed, protected_cells=len(protected), supplied=sum(CUTS_960),
                                   changed=changed, messages=evidence)
    lock_check(commitments)
    return dict(inputs=inputs, evaluator_commitments=commitments, construction=checks)


def command(phase, cap, *args):
    memory = 9 * GIB // 2 if phase == "engine" else 5 * GIB
    return [str(LAUNCHER), str(memory), str(cap), sys.executable, "-B", str(ROOT / "scripts/sh1723_worker.py"),
            str(memory), phase, *map(str, args)]


def freeze_and_draw():
    from nj1606_common import CUTS_960
    from sd1716_packets import GEOMETRY, SOURCES

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    free_disk()
    end = min(deadline(1) - CLOSEOUT, awake() + 1200)
    checkpoint("STAGE1_START", 1, status="RUNNING", deadline_awake=end)
    source_1720 = checked(read(FORECAST)["proposal_freeze"])
    old = read(source_1720)
    previous = read(ROOT / "results/sealed83_1716_20261124/FREEZE.json")
    assert old["cpu_cap_seconds"] == PROPOSAL_CPU
    for spec in old["code"]:
        verify(spec)
    specs = {Path(spec["path"]).name: spec for spec in previous["assets"]}
    specs.update({name: old["read_assets"][name] for name in ("rank.dylib", "deadline.dylib", "sp1710_root.dylib")})
    copied = {}
    for name, spec in specs.items():
        destination = ASSETS / name
        shutil.copyfile(checked(spec), destination)
        copied[name] = verify(spec, destination)
    code = previous["code"] | {Path(spec["path"]).name: spec for spec in old["code"]}
    for name in ("sh1723_limit.c", "sh1723_worker.py", "sh1723_run.py", "sp1710_run.py", "sp1710_search.py",
                 "hf1715_rerank.py", "ft1578_runtime.py", "cw1656_worker.py", "ss1686_worker.py"):
        code[name] = pin(ROOT / "scripts" / name)
    for spec in code.values():
        verify(spec)
    probes = {}
    for label in ("proposal", "engine"):
        cmd = command(label, 10)
        cmd[-1] = "probe"
        test = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=30)
        probes[label] = dict(stdout=test.stdout.strip(), launcher=test.stderr.strip())
    assert awake() < end
    settings = checkpoint(
        "FREEZE", 1, status="FROZEN_BEFORE_DRAW", stage0=pin(OUT / "STAGE0.json"), forecast=pin(FORECAST),
        upstream_proposal=pin(source_1720), schedule=verify(previous["schedule"]), code=code, assets=copied,
        launcher=[pin(LAUNCHER), pin(ASSETS / "sh1723_vm.dylib")], memory_probes=probes,
        framing=dict(geometry=pin(GEOMETRY), law="L1249", cards=83, supplied_cuts=CUTS_960, total=1027),
        sources={lang: pin(SOURCES[f"hidden-{lang}"]) for lang in ("en", "fi")},
        draw="Step 1716 source and key generator with independent private source and key seeds per plant; "
             "same protected per-message suffix shuffle matched to each language's first plant at 960.",
        plants=PLANTS, shuffles=SHUFFLES, reading_order=ORDER, proposal_start_order=list(range(16)),
        proposal_cpu_seconds=PROPOSAL_CPU, selection=old["selection_rule"], workers=2,
        reading_cpu_seconds=READ_CPU, phase_cpu_limits=PHASE_CAPS, closeout_reserve_awake_seconds=CLOSEOUT,
        read_clock="Kernel CPU timers cap each phase. Existing native wall limits and subsearch logic stay in place; "
                   "a two-awake-seconds-per-CPU-second horizon, also bounded by the session, drives their deadlines. "
                   "Unused phase CPU accrues to ranked search; certified replay or full exhaustion ends a case early.",
        hard_memory=dict(general=5 * GIB, ranked=9 * GIB // 2,
                         mechanism="XNU RLIMIT_AS, both limits set before exec, with a conservative offset for "
                                   "VM mapped with no maximum access and read-only system cache submaps. "
                                   "The worker checks after exec that the excluded map covers that offset. "
                                   "The cap is on private mappings and is enforced by the kernel on allocation."),
        session_rule="At most two four-hour lane 1 sessions on the same packets and code. Resume only missing "
                     "checkpoints. No read before all 96 starts resolve and six selections are pushed. Start a read "
                     "only if 1,500 seconds remain after the 30-minute reserve; push each decision immediately. "
                     "Only the pushed full decision set permits opening the answers and grading.",
        pass_rule=read(FORECAST)["planned_settings"]["pass_rule"],
        commands=["python -B scripts/sh1723_run.py freeze", "python -B scripts/sh1723_run.py run --session 1",
                  "python -B scripts/sh1723_run.py run --session 2"])
    settings_path = OUT / "FREEZE.json"
    freeze_commit = publish("Freeze the two-session 83-card hidden-letter panel",
                            [ROOT / ".gitignore", ROOT / "scripts/sh1723_run.py", ROOT / "scripts/sh1723_worker.py",
                             ROOT / "scripts/sh1723_limit.c",
                             OUT / "START.json", OUT / "STAGE0.json", OUT / "STAGE1_START.json", settings_path])
    assert published(settings_path) == freeze_commit and awake() < end
    intake = draw(settings)
    assert awake() < end
    checkpoint("SEALED_INPUTS", 1, status="SEALED_BEFORE_SEARCH", freeze_commit=freeze_commit, **intake)
    seal = OUT / "SEALED_INPUTS.json"
    input_commit = publish("Seal six fresh 83-card hidden-letter packet hashes", [seal])
    assert published(seal) == input_commit and awake() < end
    checkpoint("STAGE1", 1, status="PUSHED", freeze_commit=freeze_commit, inputs_commit=input_commit)


def proposal_path(tag, index):
    return SOLVER / f"{tag}-start{index:02d}.json"


class Worker:
    """Reap just the owned child. The kernel controls memory and CPU."""

    def __init__(self, stem, phase, cap, args):
        free_disk()
        self.cap = cap
        self.started = awake()
        self.log = SOLVER / f"{stem}.{time.time_ns()}.log"
        with self.log.open("x") as log:
            self.child = subprocess.Popen(command(phase, cap, *args), stdout=log, stderr=subprocess.STDOUT)

    def poll(self, stop=False):
        pid, status, usage = os.wait4(self.child.pid, os.WNOHANG)
        if not pid:
            if not stop:
                return None
            self.child.kill()
            _, status, usage = os.wait4(self.child.pid, 0)
        code = self.child.returncode = os.waitstatus_to_exitcode(status)
        with self.log.open() as stream:
            launch = stream.readline().strip()
            text = stream.read().lower()
        if code == 0 and launch.startswith("RLIMIT_AS="):
            result = "FINISHED"
        elif code in (-signal.SIGPROF, -signal.SIGXCPU):
            result = "CPU_CAP"
        elif code == -signal.SIGKILL and stop:
            result = "SESSION_LIMIT"
        elif any(token in text for token in ("memoryerror", "bad_alloc", "out of memory", "cannot allocate memory")):
            result = "MEMORY_CAP"
        else:
            result = "ERROR"
        return dict(status=result, log=pin(self.log), returncode=code, launcher=launch,
                    peak_rss_bytes=usage.ru_maxrss, cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                    awake_seconds=round(awake() - self.started, 6), cap_cpu_seconds=self.cap, reaped=True)


def wait(worker, end):
    try:
        while True:
            result = worker.poll(awake() >= end)
            if result is not None:
                return result
            time.sleep(.5)
    finally:
        if worker.child.returncode is None:
            worker.poll(True)


def proposals(session, pairs):
    from ss1686_moves import prefix_hits

    stage_end = deadline(session) - CLOSEOUT
    checkpoint(f"STAGE2_START_S{session}", session, status="RUNNING", proposal_deadline_awake=stage_end)
    selection_path = OUT / "SELECTIONS.json"
    if selection_path.exists():
        published(selection_path)
        return read(selection_path)["cases"]
    progress = WORK / "start_checkpoints.json"
    rows = read(progress) or {}
    pending = deque((tag, index) for tag in ORDER for index in range(16)
                    if rows.get(tag, {}).get(str(index), {}).get("status") not in {"FINISHED", "CPU_CAP", "MEMORY_CAP"})
    active = {}
    while active or (pending and awake() + 840 < stage_end):
        try:
            while pending and len(active) < 2 and awake() + 840 < stage_end:
                tag, index = pending.popleft()
                output = proposal_path(tag, index)
                for stale in (output, output.with_suffix(".npz")):
                    stale.unlink(missing_ok=True)
                args = (*pairs[tag], SCHEDULE, output, index, PROPOSAL_CPU)
                active[tag, index] = Worker(output.stem, "proposal", PROPOSAL_CPU, args)
            for (tag, index), child in list(active.items()):
                row = child.poll(awake() >= stage_end)
                if row is None:
                    continue
                del active[tag, index]
                if row["status"] == "FINISHED":
                    output = proposal_path(tag, index)
                    guess = read(output)
                    hits = prefix_hits(read(pairs[tag][0]), guess)
                    loss = guess["stats"]["best_surrogate_loss"]
                    assert hits == guess["prefix_hits"] and math.isfinite(loss)
                    row.update(proposal=pin(output), soft=pin(output.with_suffix(".npz")), hits=hits, loss=loss)
                rows.setdefault(tag, {})[str(index)] = row
                write(progress, rows)
                print(tag, index, row["status"], row["cpu_seconds"], row.get("hits"), flush=True)
                if row["status"] == "ERROR":
                    raise RuntimeError(f"Proposal failed: {row['log']['path']}")
            if active:
                time.sleep(.5)
        except BaseException:
            for child in active.values():
                child.poll(True)
            raise
    totals, cases = {}, {}
    for tag in ORDER:
        finished = rows.get(tag, {})
        resolved = {i for i, row in finished.items() if row["status"] in {"FINISHED", "CPU_CAP", "MEMORY_CAP"}}
        totals[tag] = dict(resolved=len(resolved), finished=sum(row["status"] == "FINISHED" for row in finished.values()),
                           cpu_seconds=round(sum(row["cpu_seconds"] for row in finished.values()), 6),
                           peak_rss_bytes=max((row["peak_rss_bytes"] for row in finished.values()), default=0),
                           pending=sorted(set(range(16)) - set(map(int, resolved))))
        if len(resolved) < 16 or not totals[tag]["finished"]:
            continue
        chosen, row = min(((int(i), row) for i, row in finished.items() if row["status"] == "FINISHED"),
                          key=lambda item: (-item[1]["hits"], item[1]["loss"], item[0]))
        cases[tag] = totals[tag] | dict(index=chosen, supplied_hits=row["hits"], loss=row["loss"],
                                        proposal=verify(row["proposal"]), soft=verify(row["soft"]))
    enough = len(cases) == len(ORDER)
    checkpoint(f"STAGE2_S{session}", session, status="ALL_SELECTED" if enough else "TIME_LIMIT",
               per_case=totals, selected=cases, local_checkpoints=pin(progress) if progress.exists() else None)
    if not enough:
        publish("Checkpoint the unfinished 83-card hidden-letter proposal batches",
                [OUT / f"STAGE2_START_S{session}.json", OUT / f"STAGE2_S{session}.json"])
        return None
    checkpoint("SELECTIONS", session, status="SEALED_BEFORE_READING", cases=cases, start_checkpoints=pin(progress),
               inputs_commit=published(OUT / "SEALED_INPUTS.json"))
    publish("Seal all six 83-card hidden-letter proposal selections",
            [selection_path, OUT / f"STAGE2_START_S{session}.json", OUT / f"STAGE2_S{session}.json"])
    published(selection_path)
    return cases


def read_case(tag, session, pair, selection):
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    report = SOLVER / f"{tag}.phases.json"
    trials = read(report) or {}
    proposal, soft = checked(selection["proposal"]), checked(selection["soft"])
    end = deadline(session) - 300
    verdict, witness, replay_receipt = "TIME_CAP", None, None
    for phase, phase_limit in PHASE_CAPS:
        output = SOLVER / f"{tag}.{phase}.json"
        if phase not in trials:
            prior = sum(row["timing"]["cpu_seconds"] for row in trials.values())
            cap = min(phase_limit, READ_CPU - prior)
            if cap <= .05:
                break
            if awake() >= end:
                return None
            horizon = min(awake() + 2 * cap, end)
            child = Worker(output.stem, phase, cap, (*pair, proposal, soft, output, horizon, os.getpid()))
            timing = wait(child, end)
            raw = read(output) or {}
            status = raw.get("status", "ERROR")
            if timing["status"] == "SESSION_LIMIT":
                return None
            if status not in {"LEGAL_KEY", "REPLAY", "PROVED_KEYLESS", "BASE_ROOT_UNSAT", "UNSAT"}:
                if timing["status"] != "FINISHED":
                    status = timing["status"]
            trial = dict(status=status, timing=timing, output=pin(output) if output.exists() else None)
            if phase == "v2" and status in {"IMPROVED", "UNCHANGED"}:
                trial["reranked"] = pin(output.with_suffix(".proposal.json"))
            trials[phase] = trial
            write(report, trials)
            print(tag, phase, status, timing["cpu_seconds"], flush=True)
        trial = trials[phase]
        status = trial["status"]
        if status == "ERROR":
            raise RuntimeError(f"Reading phase failed: {trial['timing']['log']['path']}")
        if status in {"LEGAL_KEY", "REPLAY"}:
            raw = read(checked(trial["output"]))
            key = raw["key"] if status == "LEGAL_KEY" else raw["certificate"]["witness"]
            physical = replay(read(pair[0]), key, "L1249")
            replay_receipt = physical | {"text_sha256": text_hash(key["plaintext"])}
            witness = SOLVER / f"{tag}.witness.json"
            write(witness, key)
            witness, verdict = pin(witness), "CERTIFIED"
            break
        if status in {"PROVED_KEYLESS", "BASE_ROOT_UNSAT", "UNSAT"}:
            verdict = "PROVED_KEYLESS"
            break
        if "reranked" in trial:
            proposal = checked(trial["reranked"])
        if phase == "engine" and status == "MEMORY_CAP":
            verdict = status
    return dict(status=verdict, witness=witness, replay=replay_receipt, trials=trials,
                cpu_seconds=round(sum(row["timing"]["cpu_seconds"] for row in trials.values()), 6))


def reading(session, pairs, cases):
    checkpoint(f"STAGE3_START_S{session}", session, status="RUNNING", reading_order=ORDER)
    sealed = []
    for tag in ORDER:
        decision = OUT / f"DECISION_{tag}.json"
        if decision.exists():
            published(decision)
            sealed.append(tag)
            continue
        if deadline(session) - CLOSEOUT - awake() < READ_CPU:
            break
        free_disk()
        result = read_case(tag, session, pairs[tag], cases[tag])
        if result is None:
            break
        checkpoint(f"DECISION_{tag}", session, **result, selection_commit=published(OUT / "SELECTIONS.json"),
                   proposal=cases[tag]["proposal"], packet=pin(pairs[tag][0]))
        publish(f"Seal the 83-card hidden-letter {tag} decision", [decision])
        published(decision)
        sealed.append(tag)
    checkpoint(f"STAGE3_S{session}", session, status="SEALED" if len(sealed) == len(ORDER) else "TIME_LIMIT",
               decisions_pushed=sealed, remaining=[tag for tag in ORDER if tag not in sealed])
    return len(sealed) == len(ORDER)


def grade_panel(session, intake, pairs, cases):
    from nj1606_common import grade, replay
    from sd1716_run import oracle

    receipts = {tag: OUT / f"DECISION_{tag}.json" for tag in ORDER}
    commits = {tag: published(path) for tag, path in receipts.items()}
    checkpoint(f"STAGE4_START_S{session}", session, status="ALL_DECISIONS_PUSHED", commits=commits)
    planted, controls, misses = {}, {}, []
    for tag, path in receipts.items():
        result = read(path)
        if tag in SHUFFLES:
            if result["witness"] is not None:
                replay(read(pairs[tag][0]), read(checked(result["witness"])), "L1249")
            controls[tag] = dict(status=result["status"], silent=result["status"] in {
                "TIME_CAP", "MEMORY_CAP", "PROVED_KEYLESS"})
            continue
        answer = intake["evaluator_commitments"][tag]
        dest = ROOT / answer["path"]
        dest.chmod(0o600)
        truth = read(checked(answer))
        packet = read(pairs[tag][0])
        replay(packet, truth, "L1249")
        grade_row = None
        if result["witness"] is not None:
            grade_row = grade(packet, truth, read(checked(result["witness"])), "L1249")
        qualifies = bool(grade_row and 100 * grade_row["correct"] >= 98 * grade_row["total"]
                         and grade_row["ciphertext_equivalent"] and grade_row["messages"] == 9)
        fields = ("correct", "total", "hidden_correct", "residuals", "ciphertext_equivalent", "messages",
                  "forward", "decoded", "reverse", "text_sha256")
        planted[tag] = dict(decision=result["status"], qualifies=qualifies,
                            grade={field: grade_row[field] for field in fields} if grade_row else None)
        if not qualifies:
            misses.append(tag)
    qualified = sum(row["qualifies"] for row in planted.values())
    passed = qualified >= 3 and all(row["silent"] for row in controls.values())
    checkpoint("GRADES", session, status="PASS" if passed else "DID_NOT_PASS", qualified=qualified,
               plants=planted, shuffles=controls, decision_commits=commits)
    oracle_rows = {}
    for tag in misses:
        if awake() + 300 >= deadline(session):
            break
        row = oracle(tag, pairs[tag][0], cases[tag], intake["evaluator_commitments"][tag])
        oracle_rows[tag] = dict(**row, stored_used_rows=sum(field["used_supplied"] and field["stored_rank"] is not None
                                                            for field in row["candidate_ranks"].values()))
        checkpoint("MISS_ORACLE", session, status="COMPLETE" if len(oracle_rows) == len(misses) else "RUNNING",
                   rows=oracle_rows, pending=sorted(set(misses) - oracle_rows.keys()))


def run(session):
    freeze_path, seal = (OUT / f"{kind}.json" for kind in ("FREEZE", "SEALED_INPUTS"))
    published(freeze_path)
    published(seal)
    freeze, intake = read(freeze_path), read(seal)
    for spec in (*freeze["code"].values(), *freeze["assets"].values(), *freeze["launcher"], freeze["schedule"]):
        verify(spec)
    if (OUT / "GRADES.json").exists():
        return
    lock_check(intake["evaluator_commitments"])
    pairs = {tag: tuple(checked(spec[field]) for field in ("packet", "root")) for tag, spec in intake["inputs"].items()}
    cases = proposals(session, pairs)
    if cases and reading(session, pairs, cases):
        grade_panel(session, intake, pairs, cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    parser.add_argument("--session", choices=(1, 2), type=int, default=1)
    args = parser.parse_args()
    environment(WORK / "tmp")
    interruptible()
    SOLVER.mkdir(exist_ok=True)
    with (WORK / "controller.lock").open("a") as lease:
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.action == "freeze":
            assert args.session == 1 and not (OUT / "FREEZE.json").exists()
            freeze_and_draw()
            return
        if args.session == 2 and current_clock(2) is None:
            assert (OUT / "CLOSEOUT.json").exists(), "Close session 1 first"
            write(OUT / "SESSION2_START.json", dict(start_utc=utc(), start_awake=awake(), hard_awake_seconds=SESSION_SECONDS))
        assert awake() < deadline(args.session)
        run(args.session)


if __name__ == "__main__":
    main()
