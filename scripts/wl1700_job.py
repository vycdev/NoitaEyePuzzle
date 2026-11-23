"""Run the frozen 1694 puzzle search with durable round and case checkpoints."""

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import time
from unittest.mock import patch

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from wl1700_prepare import INPUTS, NULL, RECEIPTS, WORK

OUT = ROOT / "results/wholetextlong_1700/generated"
FREEZE = RECEIPTS / "FREEZE.json"
FINNISH, ENGLISH, REGRESSION = "57-fi-full", "57-en-full", "43-en-full"
HOUR = 3600
JOB_SECONDS = 47 * HOUR - 10 * 60
CAPS = {FINNISH: 40 * HOUR, NULL: 10 * HOUR, ENGLISH: JOB_SECONDS}
INTERVAL = 120
CONFLICTS = 240
DECISION_FLOOR = 12000
WATCHDOG_GRACE = 30
DONE = {"CANDIDATE", "UNSAT", "UNRESOLVED_CAP"}
CLAIMS = ("status", "elapsed_awake_seconds", "cpu_seconds", "cutoffs", "pins",
          "dropped_pins", "completed_rounds", "active_round", "ranked_prefix_hits",
          "resume_events", "transport_batches", "current_cnf", "utc")


def settings():
    return dict(job_wall_seconds=JOB_SECONDS, case_awake_seconds=CAPS,
                queues={str(n): schedule(n) for n in (1, 2)},
                checkpoint_interval_seconds=INTERVAL, conflict_budget=CONFLICTS,
                decision_budget="max(12000, 2 * variables)", solver_threads=1,
                max_workers=2, child_watchdog_grace_seconds=WATCHDOG_GRACE)


def schedule(workers):
    if workers == 1:
        return {"A": [FINNISH, NULL, ENGLISH]}
    if workers == 2:
        return {"A": [FINNISH], "B": [NULL, ENGLISH]}
    raise ValueError("LONGJOB_WORKERS must be 1 or 2")


@contextmanager
def own_run(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "job.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield lock.fileno()


def verified_freeze():
    import platform

    freeze = read(FREEZE)
    if freeze["settings"] != settings():
        raise ValueError("Job settings differ from the freeze")
    for spec in freeze["code"] + freeze["assets"] + freeze["sources"]:
        verify(spec)
    for spec in freeze["sources"]:
        verify(spec, ROOT / (ROOT / spec["path"]).relative_to(INPUTS))
    verify(freeze["native_sat"])
    if platform.python_version() != freeze["runtime"]["python"]:
        raise ValueError("Python differs from the freeze")
    return freeze, pin(FREEZE)["sha256"]


def packet_path(case):
    return INPUTS / "inputs" / f"{case}.json"


def root_path(case):
    return INPUTS / "inputs" / f"{case}.root.json"


def answer_path(case):
    return INPUTS / "evaluator" / f"{case}.json"


def soft_path(case):
    return INPUTS / "run" / f"{case}.soft.npz"


def stage_name(directory, case):
    return directory / case / "CHECKPOINT.json"


def round_digest(rounds):
    return hashlib.sha256(json.dumps(rounds, sort_keys=True).encode()).hexdigest()


class Checkpoint:
    def __init__(self, args, identity):
        self.path = stage_name(args.run_dir, args.child)
        self.parent = args.parent
        self.start = awake()
        self.start_cpu = time.process_time()
        self.saved = self.start
        self.interval = args.interval
        self.delta = []
        self.journal = self.path.with_name("transport.jsonl")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        old = read(self.path)
        self.state = old or dict(case=args.child, mode=args.mode, freeze=identity,
                                 status="STARTING", completed_rounds=[], resume_events=[],
                                 cutoffs={}, pins=[], dropped_pins=[], active_round=None,
                                 transport_bytes=0, transport_batches=0,
                                 elapsed_awake_seconds=0, cpu_seconds=0)
        state = self.state
        if (state["case"], state["mode"], state["freeze"]) != (args.child, args.mode, identity):
            raise ValueError("Checkpoint belongs to a different case or freeze")
        if state["status"] in DONE:
            raise ValueError("The scheduler reopened a finished case")
        self.previous_seconds = state["elapsed_awake_seconds"]
        self.previous_cpu = state["cpu_seconds"]
        self.deadline = min(args.stop_awake, self.start + args.cap - self.previous_seconds)
        if old:
            interrupted = old["active_round"]
            state["resume_events"].append(dict(from_utc=old["utc"], at_utc=utc(),
                previous_awake_seconds=self.previous_seconds, cutoffs=old["cutoffs"].copy(),
                pins=old["pins"][:], completed_rounds=len(old["completed_rounds"]),
                completed_rounds_sha256=round_digest(old["completed_rounds"]),
                active_round=interrupted.copy() if interrupted else None,
                transport_batches=old["transport_batches"]))
        self.cutoffs = {int(row): level for row, level in state["cutoffs"].items()}

    def check_parent(self):
        if os.getppid() != self.parent:
            raise InterruptedError("The puzzle scheduler exited")

    def restore_transport(self, solver, pool):
        offset = self.state["transport_bytes"]
        if self.journal.exists():
            with self.journal.open("r+b") as stream:
                stream.truncate(offset)
                restored = 0
                while stream.tell() < offset:
                    pending = json.loads(stream.readline())
                    # Apply stored refinements with the original clause writer.
                    with patch.object(pool, "refinements", return_value=pending):
                        assert not solver.check()
                    restored += 1
                assert stream.tell() == offset and restored == self.state["transport_batches"]
        elif offset:
            raise ValueError("Missing transport checkpoint journal")

    def track_transport(self, pool):
        refinements = pool.refinements

        def remember(values):
            pending = refinements(values)
            if pending:
                self.delta.append(pending)
            return pending

        pool.refinements = remember

    def save(self, status, **details):
        self.check_parent()
        state = self.state
        if self.delta:
            with self.journal.open("ab") as stream:
                for batch in self.delta:
                    stream.write(json.dumps(batch, separators=(",", ":")).encode() + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
                state["transport_bytes"] = stream.tell()
                state["transport_batches"] += len(self.delta)
                self.delta.clear()
        self.saved = awake()
        state.update(status=status, utc=utc(),
                     elapsed_awake_seconds=self.previous_seconds + self.saved - self.start,
                     cpu_seconds=self.previous_cpu + time.process_time() - self.start_cpu,
                     **details)
        write(self.path, state)


def sat_slice(solver, pool, assumptions):
    # Reuse the frozen 1694 conflict and decision limits. The solver object
    # survives every limited return, including checkpoint and widening boundaries.
    solver.conf_budget(CONFLICTS)
    solver.dec_budget(max(DECISION_FLOOR, 2 * pool.formula.variables))
    return solver.solve_limited(assumptions=assumptions)


def search(args):
    import numpy as np
    import scipy
    import wt1694_solver as engine

    freeze, identity = verified_freeze()
    if (np.__version__, scipy.__version__) != (freeze["runtime"]["numpy"], freeze["runtime"]["scipy"]):
        raise ValueError("Smoother runtime differs from the freeze")
    engine.BINARY = INPUTS / "rank.dylib"
    engine.SOURCE = INPUTS / "scripts"
    label = args.child
    cp = Checkpoint(args, identity)
    state = cp.state
    packet, root = packet_path(label), root_path(label)
    soft = soft_path(label)
    if label == ENGLISH:
        soft = cp.path.with_name("soft.npz")
    allowed = [packet, root, soft, soft.with_suffix(".partial.npz"), cp.path,
               cp.path.with_suffix(".json.tmp"), cp.journal,
               INPUTS / "scripts/rx1254_soft.py", INPUTS / "scripts/nh1266_soft.py"]
    if args.mode == "smoke":
        allowed.append(answer_path(label))
    engine.limit_search_reads(allowed)
    case = engine.stock.load_case(packet)
    if state.get("soft"):
        verify(state["soft"], soft)
    if not soft.exists():
        cp.save("SMOOTHING")
        partial = soft.with_suffix(".partial.npz")
        summary = engine.smooth(case, partial)
        with partial.open("r+b") as stream:
            os.fsync(stream.fileno())
        partial.replace(soft)
        cp.save("RANKING", smoother=summary, soft=pin(soft))
    else:
        cp.save("RANKING")

    with np.load(soft, allow_pickle=False) as data:
        q = data["q"].tolist()
        ranking, counts = engine.NativeRanking().rows(case, data["moves"], progress=cp.check_parent)
    guess = dict(q=q, T=[row[0] for row in ranking])
    adapted = engine.adapt(case)
    encoded = engine.encrypt(adapted["crib"], q, guess["T"], case.readers)
    hits = sum(x == y for r, s in zip(encoded, adapted["ciphertext"], strict=True)
               for x, y in zip(r, s, strict=True))
    archived = freeze["archived_ranked"].get(label)
    if archived:
        assert hits == archived["ranked_prefix_hits"]
    pinned = engine.pinned_rows(case)
    cp.save("BUILDING", menu_counts=counts, ranked_prefix_hits=hits, initial_pins=pinned,
            supplied=sum(map(len, adapted["crib"])))

    variant = "stock" if label == REGRESSION else "compact"
    with engine.solver_for(variant) as solver:
        pool = engine.stock.build(solver, case, read(root), variant)
        base = pool.formula.counts()
        if label in freeze["initial_cnf"]:
            assert base == freeze["initial_cnf"][label]
        if pool.names is None:
            cp.save("UNSAT", reason="root contradiction", base_cnf=base)
            return
        gates = engine.Cuts.build(pool, ranking, pinned)
        solver.set_phases(engine.key_phases(pool, guess))
        restricted = pool.formula.counts()
        if archived:
            assert restricted == archived["restricted_cnf"]
            assert pinned == archived["initial_pins"]
        if variant == "compact":
            cp.restore_transport(solver, pool)
            cp.track_transport(pool)
        if "current_cnf" in state:
            assert state["current_cnf"] == pool.formula.counts()
        cp.save("SEARCHING", base_cnf=base, restricted_cnf=restricted,
                current_cnf=pool.formula.counts())
        if args.mode == "smoke":
            truth = read(answer_path(label))
            # Name literals are omitted and the ranked guards stay inactive.
            given = engine.stock.assumptions(pool, dict(q=[], T=truth["T"]))
            assert engine.FALSE not in given
            smoke_search(cp, engine, solver, pool, given)
        else:
            ranked_search(cp, engine, solver, pool, gates, pinned, ranking, guess)


def smoke_search(cp, engine, solver, pool, given):
    while awake() < cp.deadline:
        cp.check_parent()
        result = sat_slice(solver, pool, given)
        if awake() >= cp.deadline:
            break
        if result is True:
            key, _ = engine.stock.extract(pool, solver, "eager")
            cp.save("CANDIDATE", certificate=key, smoke_move_literals=len(given),
                    smoke_name_literals=0, current_cnf=pool.formula.counts())
            return
        if result is False:
            cp.save("UNSAT", current_cnf=pool.formula.counts())
            return
        if awake() - cp.saved >= cp.interval:
            cp.save("SEARCHING", current_cnf=pool.formula.counts())
    cp.save("UNRESOLVED_CAP", reason="smoke awake cap", current_cnf=pool.formula.counts())


def ranked_search(cp, engine, solver, pool, gates, pinned, ranking, guess):
    state = cp.state
    rounds = state["completed_rounds"]
    # Recover the original row insertion order, which JSON's sorted keys changes.
    cutoffs = dict.fromkeys(gates.levels, engine.LEVELS[0])
    cutoffs.update(cp.cutoffs)
    pins = set(state["pins"] if cp.cutoffs else pinned)

    def publish(status, current, **extra):
        cp.save(status, active_round=current, cutoffs=cutoffs.copy(), pins=sorted(pins),
                dropped_pins=sorted(set(pinned) - pins),
                current_cnf=pool.formula.counts(), native_sat=solver.accum_stats(), **extra)

    while awake() < cp.deadline:
        active = gates.assumptions(cutoffs, pins)
        current = state["active_round"] or dict(
            number=len(rounds) + 1, cutoffs_before=cutoffs.copy(), pins_before=sorted(pins),
            calls=0, conflicts=0, seconds=0)
        assert current["number"] == len(rounds) + 1
        assert {int(row): lvl for row, lvl in current["cutoffs_before"].items()} == cutoffs
        assert current["pins_before"] == sorted(pins)
        start = awake()
        before = solver.accum_stats()["conflicts"]
        past_seconds, past_conflicts = current["seconds"], current["conflicts"]

        def measure():
            current.update(seconds=past_seconds + awake() - start,
                           conflicts=past_conflicts + solver.accum_stats()["conflicts"] - before)

        if state["resume_events"] and "entered_round" not in state["resume_events"][-1]:
            state["resume_events"][-1].update(entered_round=current["number"],
                restored_rounds_sha256=round_digest(rounds),
                restored_cutoffs=cutoffs.copy(), restored_pins=sorted(pins),
                restored_transport_batches=state["transport_batches"])
        publish("SEARCHING", current)
        while awake() < cp.deadline:
            cp.check_parent()
            result = sat_slice(solver, pool, list(active))
            current["calls"] += 1
            if result is None:
                if awake() - cp.saved >= cp.interval:
                    measure()
                    publish("SEARCHING", current)
                continue
            measure()
            if result is True:
                key, _ = engine.stock.extract(pool, solver, "eager")
                assert all(m is None or key["T"][x] in ranking[x][:m] for x, m in cutoffs.items())
                assert all(key["T"][x] == guess["T"][x] for x in pins)
                if awake() >= cp.deadline:
                    publish("UNRESOLVED_CAP", current, reason="case or job time limit")
                    return
                current["status"] = "SAT"
                rounds.append(current)
                publish("CANDIDATE", None, certificate=key)
                return
            core = list(solver.get_core() or [])
            if awake() >= cp.deadline:
                publish("UNRESOLVED_CAP", current, reason="case or job time limit")
                return
            current.update(status="UNSAT", core=[list(active[lit]) for lit in core],
                           **engine.relax_core(core, active, cutoffs, pins))
            rounds.append(current)
            if not core:
                publish("UNSAT", None, reason="empty assumption core")
                return
            publish("SEARCHING", None)
            break
        else:
            measure()
            publish("UNRESOLVED_CAP", current, reason="case or job time limit")
            return
    publish("UNRESOLVED_CAP", state["active_round"], reason="case or job time limit")


def grade(directory, label, candidate):
    from ds1484_packets import replay
    from cl1466_engine import load_case

    path = stage_name(directory, label).with_name("GRADE.json")
    if (old := read(path)) is not None:
        verify(old["candidate"], stage_name(directory, label))
        return old
    # The search worker has already sealed its candidate without the planted key.
    case = load_case(packet_path(label))
    key = candidate["certificate"]
    plaintext = replay(case.packet(), key)
    assert len(plaintext) == 1027 and len(key["plaintext"]) == 9
    result = dict(status="CERTIFIED", exact_messages=9, letters_replayed=len(plaintext),
                  candidate=pin(stage_name(directory, label)))
    if label != NULL:
        truth = read(answer_path(label))
        assert key["plaintext"] == truth["plaintext"]
        used = {x for body in truth["plaintext"] for x in body[:-1]}
        names = [i for i, (x, y) in enumerate(zip(key["q"], truth["q"], strict=True)) if x == y]
        moves = [i for i, (x, y) in enumerate(zip(key["T"], truth["T"], strict=True)) if x == y]
        result.update(names_matched=len(names), names_total=case.n, matched_name_sites=names,
                      moves_matched=len(moves), moves_total=case.a, matched_move_rows=moves,
                      used_move_rows=sorted(used), used_moves_matched=len(used.intersection(moves)),
                      unused_move_rows=sorted(set(range(case.a)) - used))
    else:
        result["null_key_found"] = True
    write(path, result)
    return result


def view(directory, label):
    row = read(stage_name(directory, label))
    if row is None:
        return {"status": "PENDING"}
    public = {k: row[k] for k in CLAIMS if k in row}
    if row["status"] == "CANDIDATE":
        public.update(grade(directory, label, row))
    elif "reason" in row:
        public["reason"] = row["reason"]
    return public


def report(directory, queues, ends, active, *, final=False):
    cases = {label: view(directory, label) | {"slot": slot}
             for slot, labels in queues.items() for label in labels}
    detail = dict(utc=utc(), remaining_wall_seconds=max(0, ends - time.time()),
                  schedule=queues, running={slot: label for slot, (label, _) in active.items()},
                  running_pids={slot: child.proc.pid for slot, (_, child) in active.items()},
                  finished_cases=[label for label, row in cases.items()
                                  if row["status"] in {"CERTIFIED", "UNSAT", "UNRESOLVED_CAP"}],
                  cases=cases)
    write(directory / "PROGRESS.json", detail)
    if final:
        write(directory / "RESULT.json", detail)


def cap_from_scheduler(directory, label, identity, reason, elapsed=None, cpu=None):
    path = stage_name(directory, label)
    row = read(path) or dict(case=label, freeze=identity, elapsed_awake_seconds=0,
                            cpu_seconds=0, cutoffs={}, pins=[], dropped_pins=[],
                            completed_rounds=[], active_round=None)
    if elapsed is not None:
        row["elapsed_awake_seconds"] = max(row["elapsed_awake_seconds"], elapsed)
        row["cpu_seconds"] = max(row["cpu_seconds"], cpu)
    row.update(status="UNRESOLVED_CAP", reason=reason, utc=utc())
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, row)


def run_job(directory, queues, caps, wall_seconds, *, resume, interval=INTERVAL, mode="ranked"):
    free_disk()
    with own_run(directory) as lock:
        _, identity = verified_freeze()
        plan_path = directory / "JOB.json"
        plan = read(plan_path)
        expected = dict(freeze=identity, cases=list(caps), caps=caps, wall_seconds=wall_seconds,
                        interval=interval, mode=mode)
        if plan is None:
            plan = dict(settings=expected, started_utc=utc(), deadline_epoch=time.time() + wall_seconds)
            write(plan_path, plan)
        elif not resume or plan["settings"] != expected:
            raise ValueError("Use --resume with the same frozen case settings")
        ends = plan["deadline_epoch"]
        active = {}
        paths = [stage_name(directory, label) for label in caps]
        last_snapshot, last_report = None, 0
        try:
            while True:
                for slot, (label, child) in list(active.items()):
                    timing = child.poll()
                    if timing is None:
                        continue
                    del active[slot]
                    write(child.log.with_suffix(".timing.json"), timing)
                    path = stage_name(directory, label)
                    row = read(path) or {}
                    if row.get("status") in DONE:
                        continue
                    if timing["watchdog"] in ("time", "memory"):
                        limit = timing["watchdog"]
                        cap_from_scheduler(directory, label, identity, f"solver watchdog {limit} limit",
                                           child.case_seconds_before + timing["awake_seconds"],
                                           child.case_cpu_before + timing["cpu_seconds"])
                    else:
                        raise RuntimeError(f"{label} solver stopped before a final checkpoint: {child.log}")
                for slot, labels in queues.items():
                    if slot in active:
                        continue
                    for label in labels:
                        row = read(stage_name(directory, label)) or {}
                        if row.get("status") in DONE:
                            continue
                        remaining_wall = ends - time.time()
                        previous = row.get("elapsed_awake_seconds", 0)
                        if remaining_wall <= 0 or caps[label] <= previous:
                            cap_from_scheduler(directory, label, identity, "case or job time limit")
                            continue
                        remaining = min(caps[label] - previous, remaining_wall)
                        log = directory / f"{label}-{time.time_ns()}.log"
                        child = Child(Path(__file__).name, lambda started: (
                            "--child", label, "--run-dir", directory, "--parent", os.getpid(),
                            "--stop-awake", started + remaining, "--cap", caps[label],
                            "--interval", interval, "--mode", mode),
                            log, remaining + WATCHDOG_GRACE, lock)
                        child.case_seconds_before = previous
                        child.case_cpu_before = row.get("cpu_seconds", 0)
                        active[slot] = (label, child)
                        break
                updates = tuple(path.stat().st_mtime_ns if path.exists() else 0 for path in paths)
                workers = tuple((slot, child.proc.pid) for slot, (_, child) in active.items())
                snapshot = updates, workers
                if not active or snapshot != last_snapshot or awake() - last_report >= interval:
                    report(directory, queues, ends, active, final=not active)
                    last_snapshot, last_report = snapshot, awake()
                if not active:
                    return read(directory / "RESULT.json")
                time.sleep(2)
        finally:
            for _, child in active.values():
                timing = child.poll("interrupted")
                write(child.log.with_suffix(".timing.json"), timing)


def stop(signum, _frame):
    raise InterruptedError(f"Puzzle scheduler received signal {signum}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--child", help=argparse.SUPPRESS)
    parser.add_argument("--run-dir", type=Path, default=OUT, help=argparse.SUPPRESS)
    parser.add_argument("--parent", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--stop-awake", type=float, help=argparse.SUPPRESS)
    parser.add_argument("--cap", type=float, help=argparse.SUPPRESS)
    parser.add_argument("--interval", type=float, default=INTERVAL, help=argparse.SUPPRESS)
    parser.add_argument("--mode", choices=("ranked", "smoke"), default="ranked", help=argparse.SUPPRESS)
    args = parser.parse_args()
    environment(WORK / "tmp")
    if args.child:
        search(args)
    else:
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            signal.signal(sig, stop)
        queues = schedule(int(os.getenv("LONGJOB_WORKERS", "1")))
        run_job(OUT, queues, CAPS, JOB_SECONDS, resume=args.resume)


if __name__ == "__main__":
    main()
