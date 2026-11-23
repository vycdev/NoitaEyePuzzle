"""Rehearse and draft a resumable one-worker 43-card practice job."""
import argparse
from contextlib import nullcontext
from io import BytesIO
import json
import os
from pathlib import Path
from types import SimpleNamespace

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from cw1656_worker import timed_solver
from fm1577_worker import limit_reads
from nj1606_common import replay
from sc1409_replay_io import text_hash
from sc1409_replay_sat import FALSE, TRUE
from sn1674_replay import Replay
from sp1665_search import extract, model_values, prefix_case, stock
from ss1686_moves import frequency
from ss1686_worker import check_prefix, phases, pin_rows, restrict_radius
from ss1691_preflight import OPENED
from ss1691_run import ARM_43, FREEZE, qualifies, verify_pipeline
from ss1691_runtime import (OUT, PYTHON, ROOT, STOCK, TIMER, WORK, awake, boundary, checkpoint,
                            child, copy, longjob, pin, read, setup, status, utc, verify, write)

DRAFT = OUT / "LONGJOB_DRAFT.json"
BASE = WORK / "long"
LONG_CAP = 10800
FINISHED = {"REPLAY", "RESTRICTED_EXHAUSTED", "BASE_ROOT_UNSAT", "TIME_CAP"}


class Deadline(Exception):
    """The arm used its remaining awake allowance."""


def restore_clauses(stream, pool):
    """Restore complete journal records, discarding a torn final write."""
    stream.seek(0)
    count = cells = 0
    for line in stream:
        if not line.endswith(b"\n"):
            stream.seek(-len(line), os.SEEK_CUR)
            stream.truncate()
            break
        clause = json.loads(line)
        assert all(1 < abs(lit) <= pool.formula.variables for lit in clause)
        with pool.formula.section("blocking"):
            pool.formula.add(*clause)
        count += 1
        cells += len(clause)
    return count, cells


def journal_control():
    stream = BytesIO(b"[-2,3]\n[-3,4]\n[2")
    with Cadical300() as solver:
        formula = SimpleNamespace(variables=4, section=lambda _: nullcontext(), add=lambda *clause: solver.add_clause(clause))
        assert restore_clauses(stream, SimpleNamespace(formula=formula)) == (2, 4)
        assert stream.getvalue() == b"[-2,3]\n[-3,4]\n"
        assert solver.solve(assumptions=[2, 4])
        assert not solver.solve(assumptions=[2, -4])
    return dict(restored_clauses=2, restored_literals=4, torn_record_dropped=True)


def finish(args):
    output, journal = args.output, args.journal
    limit_reads([args.packet, args.root, args.proposal, args.bridge, output, journal,
                 output.with_suffix(".json.tmp")])
    packet, root, proposed = (read(path) for path in (args.packet, args.root, args.proposal))
    crop = prefix_case(load_case(args.packet))
    tracer = Replay(packet)
    previous = read(output)
    assert previous is None or (previous["identity"] == args.identity and previous["status"] == "RUNNING")
    consumed = previous["total_awake_seconds"] if previous else 0.0
    prior_stats = previous["sat_total"] if previous else {}
    attempt = previous["attempt"] + 1 if previous else 1
    stop = args.started + args.cap - 1
    pinned = frequency(packet)[0][:args.width] if args.arm == "P" else []
    certificate = None
    last = float("-inf")

    def guard():
        if os.getppid() != args.parent:
            raise InterruptedError("Puzzle controller exited")
        if awake() >= stop:
            raise Deadline

    with Cadical300() as solver, journal.open("a+b", buffering=0) as records:
        pool, _ = stock(solver, crop, root)
        build_seconds = awake()-args.started
        shape = pool.formula.counts()
        if pool.names is not None:
            matches = restrict_radius(pool, proposed["T"], args.width) if args.arm == "R" else []
            if args.arm == "P":
                pin_rows(pool, proposed["T"], pinned)
            phases(solver, pool, proposed, matches)
        restricted = pool.formula.counts()
        if previous:
            assert previous["base_cnf"] == shape and previous["restricted_cnf"] == restricted
        rejected, clause_cells = restore_clauses(records, pool)
        restored = rejected
        assert not previous or restored >= previous["suffix_clauses"]

        def snapshot(result, *, force=True):
            nonlocal last
            now = awake()
            if not force and now-last < 5:
                return
            last = now
            attempt_s = now-args.started
            observed = solver.accum_stats()
            write(output, dict(status=result, identity=args.identity, arm=args.arm, width=args.width,
                               pins=pinned, attempt=attempt, resumed_from_awake_seconds=consumed,
                               restored_suffix_clauses=restored, total_awake_seconds=consumed+attempt_s,
                               attempt_seconds=attempt_s, build_seconds=build_seconds,
                               resume_available_seconds=args.cap, prefix_models=rejected + bool(certificate),
                               suffix_clauses=rejected, suffix_clause_cells=clause_cells,
                               base_cnf=shape, restricted_cnf=restricted, certificate=certificate,
                               sat_this_attempt=observed, sat_total={
                                   name: count+prior_stats.get(name, 0) for name, count in observed.items()}))

        snapshot("RUNNING")
        if pool.names is None:
            snapshot("BASE_ROOT_UNSAT")
            return
        try:
            values = model_values(solver)
            with timed_solver(solver, args.bridge) as (deadline, timed_out):
                while True:
                    guard()
                    deadline(stop)
                    solver.conf_budget(4096)
                    solver.dec_budget(max(12000, 2*pool.formula.variables))
                    found = solver.solve_limited()
                    if timed_out():
                        raise Deadline
                    if found is False:
                        snapshot("RESTRICTED_EXHAUSTED")
                        return
                    if found is True:
                        key, pushes, text = extract(pool, packet, values)
                        check_prefix(pool, key)
                        assert all(key["T"][j] == proposed["T"][j] for j in pinned)
                        if args.arm == "R":
                            assert sum(a != b for a, b in zip(key["T"], proposed["T"], strict=True)) <= args.width
                        if text is not None:
                            key["plaintext"] = text
                            replay(packet, key, "L1249")
                            certificate = dict(witness=key, seconds=consumed+awake()-args.started)
                            snapshot("REPLAY")
                            return
                        _, failure = tracer.decode(key["T"], pushes)
                        assert failure is not None
                        literals = failure.literals(pool)
                        assert all(lit in values for lit in literals) and FALSE not in literals
                        clause = [-lit for lit in sorted(literals) if lit != TRUE]
                        records.write(json.dumps(clause, separators=(",", ":")).encode() + b"\n")
                        os.fsync(records.fileno())
                        with pool.formula.section("blocking"):
                            pool.formula.add(*clause)
                        rejected += 1
                        clause_cells += len(clause)
                    snapshot("RUNNING", force=False)
        except Deadline:
            snapshot("TIME_CAP")


def unit_spec(tag, arm, width, selected_spec):
    frozen = dict(freeze=pin(FREEZE), worker=pin(Path(__file__).resolve()), tag=tag,
                  arm=arm, width=width, cap_s=LONG_CAP, **selected_spec)
    for name in ("freeze", "worker", "packet", "root", "proposal"):
        verify(frozen[name])
    import hashlib

    identity = hashlib.sha256(json.dumps(frozen, sort_keys=True).encode()).hexdigest()
    return frozen, identity


def run_unit(tag, arm, width, selected_spec, directory, *, interrupt=None, end=None):
    spec, identity = unit_spec(tag, arm, width, selected_spec)
    directory.mkdir(parents=True, exist_ok=True)
    unit = f"{tag}-{arm}{width}"
    output = directory / f"{unit}.json"
    journal = directory / f"{unit}.suffix.jsonl"
    old = read(output)
    if old:
        assert old["identity"] == identity
        if old["status"] in FINISHED:
            return dict(status=old["status"], reused_terminal=True, snapshot=pin(output)), old
    cap = spec["cap_s"] - (old["total_awake_seconds"] if old else 0)
    if end is not None:
        cap = min(cap, end-awake())
    paths = [ROOT / spec[name]["path"] for name in ("packet", "root", "proposal")]
    results = child("ss1691_long.py",
                    lambda started: ("finish", *paths, TIMER, output, journal, arm, width,
                                     identity, started, cap, os.getpid()),
                    unit, cap, directory, interrupt_after=interrupt)
    raw = read(output) or {}
    state = status(raw, results)
    if results["watchdog"] == "resume_rehearsal" and raw.get("status") == "RUNNING":
        state = "INTERRUPTED_WITH_CHECKPOINT"
    receipt = dict(status=state, timing=results, snapshot=pin(output) if raw else None,
                   suffix_journal=pin(journal) if journal.exists() else None,
                   resumed_attempt=raw.get("attempt"), prefix_models=raw.get("prefix_models"))
    if state == "REPLAY":
        witness = raw["certificate"]["witness"]
        receipt.update(physical=replay(read(paths[0]), witness, "L1249"), plaintext_sha256=text_hash(witness["plaintext"]))
    return receipt, raw


def summarize(raw):
    return {k: raw[k] for k in ("status", "identity", "attempt", "build_seconds", "attempt_seconds",
                               "resumed_from_awake_seconds", "total_awake_seconds", "restored_suffix_clauses",
                               "suffix_clauses", "sat_this_attempt", "resume_available_seconds")}


def rehearse():
    end = boundary("STAGE3_DRAFT")
    verify_pipeline()
    preflight, pilot = (read(OUT / name) for name in ("STAGE0.json", "STAGE1.json"))
    assert pilot["status"] == "DID_NOT_PASS"
    journal_check = journal_control()
    order = sorted(OPENED, key=lambda tag: qualifies(pilot["cases"][tag]["first_grade"]))
    specs = {tag: {key: preflight["inputs"][tag][key] for key in ("packet", "root")}
             | {"proposal": pilot["cases"][tag]["proposal"]} for tag in OPENED}
    candidates = [(tag, arm, width) for tag in order for arm, width, _ in ARM_43
                  if pilot["cases"][tag]["attempts"].get(f"{arm}{width}", {}).get("status") == "TIME_CAP"]
    if not candidates:
        candidates = [(tag, arm, width) for tag in order for arm, width, _ in ARM_43
                      if pilot["cases"][tag]["attempts"].get(f"{arm}{width}", {}).get("status") != "REPLAY"]
    tag, arm, width = candidates[0]
    trial = BASE / "rehearsal"
    first, old = run_unit(tag, arm, width, specs[tag], trial, interrupt=132, end=end-105)
    assert first["status"] == "INTERRUPTED_WITH_CHECKPOINT" and old["attempt"] == 1, first
    prior_arm = pilot["cases"][tag]["attempts"][f"{arm}{width}"]
    baseline = read(ROOT / verify(prior_arm["snapshot"])["path"])
    assert baseline["cnf"] == old["base_cnf"] and baseline["pins"] == old["pins"]
    old_copy = trial / "pre-interrupt-checkpoint.json"
    write(old_copy, old)
    first["snapshot_before_resume"] = pin(old_copy)
    first.pop("snapshot")
    second, new = run_unit(tag, arm, width, specs[tag], trial, interrupt=90, end=end-10)
    assert second["status"] in FINISHED | {"INTERRUPTED_WITH_CHECKPOINT"}, second
    assert new["attempt"] == 2 and new["identity"] == old["identity"]
    assert new["resumed_from_awake_seconds"] == old["total_awake_seconds"]
    assert new["resume_available_seconds"] < old["resume_available_seconds"]
    assert new["restored_suffix_clauses"] >= old["suffix_clauses"]
    assert new["total_awake_seconds"] > old["total_awake_seconds"]
    reuse = {
        f"{label}-{kind}{size}": pilot["cases"][label]["attempts"][f"{kind}{size}"]
        for label in OPENED for kind, size, _ in ARM_43
        if pilot["cases"][label]["attempts"][f"{kind}{size}"]["status"] in FINISHED - {"TIME_CAP"}
    }
    write(DRAFT, dict(status="TESTED_DRAFT_ONLY", step=1691, submitted=False,
                      available_after_utc="2026-11-24T00:22:00Z", cwd=str(ROOT),
                      command=[str(PYTHON), "-B", "scripts/ss1691_long.py", "run"],
                      workers=1, threads_per_worker=1, child_limit_gib=5,
                      expected_max_seconds=(4-len(reuse))*LONG_CAP+300, prior_terminal_arms=reuse,
                      frozen=pin(FREEZE), implementation=pin(Path(__file__).resolve()), inputs=specs,
                      case_order=order, arm_order=[(a, w, LONG_CAP) for a, w, _ in ARM_43],
                      checkpointed="Completed arms, charged awake budget, counters, and all complete "
                      "failed-suffix clauses. In-memory solver learning starts afresh after interruption.",
                      rules="Reuse the opened 43-card proposals and terminal arms. Extend unresolved arms "
                      "in eight-pin then radius-six order. Stop each arm at the first verified replay, "
                      "exact restricted exhaustion, or three hours of cumulative awake search.",
                      rehearsal=dict(tag=tag, arm=f"{arm}{width}", journal_control=journal_check,
                                      first=first, before=summarize(old),
                                      second=second, after=summarize(new), utc=utc())))
    checkpoint("STAGE3_DRAFT", status="TESTED_DRAFT_ONLY", draft=pin(DRAFT))
    longjob()


def production():
    spec = read(DRAFT)
    assert spec["status"] == "TESTED_DRAFT_ONLY"
    verify(spec["frozen"])
    verify(spec["implementation"])
    verify_pipeline()
    directory = BASE / "production"
    directory.mkdir(parents=True, exist_ok=True)
    rehearsal = spec["rehearsal"]
    resume_unit = f"{rehearsal['tag']}-{rehearsal['arm']}"
    resume_output = directory / f"{resume_unit}.json"
    if not resume_output.exists():
        for field, filename in (("suffix_journal", f"{resume_unit}.suffix.jsonl"),
                                ("snapshot", f"{resume_unit}.json")):
            saved = rehearsal["second"][field]
            copy(ROOT / saved["path"], directory / filename, saved)
    rows = {}
    for tag in spec["case_order"]:
        for arm, width, _ in ARM_43:
            name = f"{tag}-{arm}{width}"
            existing = spec["prior_terminal_arms"].get(name)
            if existing:
                raw = read(ROOT / verify(existing["snapshot"])["path"])
                assert raw["status"] == existing["status"]
                if existing["status"] == "REPLAY":
                    witness = raw["certificate"]["witness"]
                    replay(read(ROOT / verify(spec["inputs"][tag]["packet"])["path"]), witness, "L1249")
                rows[name] = existing | dict(reused_terminal=True)
            else:
                rows[name], _ = run_unit(tag, arm, width, spec["inputs"][tag], directory)
            write(directory / "DECISIONS.json", rows)
            if rows[name]["status"] not in FINISHED:
                raise RuntimeError(f"Unresolved child failure for {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("rehearse")
    commands.add_parser("run")
    arm = commands.add_parser("finish")
    for name in ("packet", "root", "proposal", "bridge", "output", "journal"):
        arm.add_argument(name, type=Path)
    arm.add_argument("arm", choices=("P", "R"))
    arm.add_argument("width", type=int)
    arm.add_argument("identity")
    arm.add_argument("started", type=float)
    arm.add_argument("cap", type=float)
    arm.add_argument("parent", type=int)
    args = parser.parse_args()
    if args.mode == "finish":
        finish(args)
    else:
        setup()
        (rehearse if args.mode == "rehearse" else production)()
