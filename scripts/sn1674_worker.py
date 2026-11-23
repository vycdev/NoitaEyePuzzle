"""Run the 1665 split with move-only clauses after failed hidden-letter replay."""

import argparse
import ctypes
import json
import os
from pathlib import Path

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from cw1656_worker import timed_solver
from fm1577_worker import limit_reads
from ft1578_runtime import awake, read, write
from nj1606_common import replay
from sn1674_replay import Profile, Replay, unused_row_completions
from sp1665_search import Partition, extract, model_values, prefix_case, stock


class Deadline(Exception):
    """The practice run reached its measured awake cap."""


def search(args):
    def check_parent():
        if os.getppid() != args.parent:
            raise InterruptedError("Puzzle controller exited")

    def guard():
        check_parent()
        if awake() >= stop:
            raise Deadline

    check_parent()
    limit_reads([args.packet, args.root, args.freeze, args.bridge, args.output,
                 args.output.with_suffix(".json.tmp"), args.clauses])
    stop = args.started + args.cap - 2.0
    policy = read(args.freeze)["split"]
    data = read(args.packet)
    crop = prefix_case(load_case(args.packet))
    root = read(args.root)
    assert not data["names"] and dict(data["moves"]) == {0: list(range(data["n"]))}
    assert sum(map(len, crop.crib)) == args.supplied
    traced = Replay(data)
    unused = unused_row_completions(crop, root)
    candidate = None
    stage = "build"
    last = float("-inf")
    attempt_seconds = explanation_seconds = 0.0

    with Cadical300() as solver, args.clauses.open("x", buffering=1) as log:
        pool, types = stock(solver, crop, root)
        initial = pool.formula.counts()
        build_seconds = awake() - args.started
        pieces = Partition(solver, pool, types, policy, guard)
        values = model_values(solver)
        profile = Profile(pool, unused)

        def publish(status, *, force=False):
            nonlocal last
            now = awake()
            if not force and now - last < 15:
                return
            check_parent()
            last = now
            elapsed = now - args.started
            write(args.output, dict(
                status=status, stage=stage, cnf=initial, build_seconds=build_seconds,
                elapsed=elapsed, partition_finished_s=pieces.partition_seconds,
                sat=solver.accum_stats(), **pieces.snapshot(), top_letters=pieces.letters,
                prefix_models_per_awake_s=pieces.model_count / elapsed,
                prefix_model_extract_and_replay_s=attempt_seconds, explanation_and_clause_s=explanation_seconds,
                profile=profile.summary(), certificate=candidate,
                plans={":".join(map(str, path)): plan for path, plan in pieces.plans.items()},
                open_frontier=pieces.frontier(), pieces=[vars(piece) for piece in pieces.pieces.values()],
            ))

        def accept(piece):
            nonlocal candidate, attempt_seconds, explanation_seconds
            guard()
            before = awake()
            assert all(lit in values for lit in piece.literals)
            key, pushes, text = extract(pool, data, values)
            attempt_seconds += awake() - before
            if text is None:
                before = awake()
                _, failure = traced.decode(key["T"], pushes)
                assert failure is not None
                literals = failure.literals(pool)
                assert all(lit in values for lit in literals)
                with pool.formula.section("blocking"):
                    pool.formula.add(*(-lit for lit in sorted(literals) if lit > 1))
                pieces.unreadable += 1
                row = profile.record(failure, literals)
                log.write(json.dumps(row, separators=(",", ":")) + "\n")
                explanation_seconds += awake() - before
                return False
            key["plaintext"] = text
            replay(data, key, "L1249")
            guard()
            candidate = dict(witness=key, path=piece.path, seconds=awake() - args.started)
            return True

        publish("RUNNING", force=True)
        try:
            stage = "partition"
            pieces.partition()
            pieces.partition_seconds = awake() - args.started
            stage = "search"
            publish("RUNNING", force=True)
            with timed_solver(solver, args.bridge) as (deadline, timed_out):
                while pieces.queue:
                    guard()
                    deadline(stop)
                    if pieces.visit(accept, timed_out):
                        break
                    publish("RUNNING")
        except Deadline:
            publish("TIME_CAP", force=True)
            return
        assert profile.widths.total() == pieces.unreadable
        assert candidate or not pieces.snapshot()["root_open"]
        publish("REPLAY" if candidate else "PREFIX_EXHAUSTED", force=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("packet", "root", "freeze", "bridge", "output", "clauses"):
        parser.add_argument(path, type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    parser.add_argument("supplied", type=int)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    search(parser.parse_args())
