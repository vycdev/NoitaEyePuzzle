"""Run the frozen 1665 split on a canonical L1249 prefix formula."""

import argparse
from collections import Counter
import ctypes
import os
from pathlib import Path
from time import process_time

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from cw1656_worker import timed_solver
from fm1577_worker import limit_reads
from ft1578_runtime import awake, read, write
from nj1606_common import replay
from pc1675_classes import add_classes
from pc1675_lazy import lazy_keys
from sp1665_search import Partition, extract, model_values, prefix_case, stock
from sp1665_worker import Deadline


def search(args):
    def check_parent():
        if os.getppid() != args.parent:
            raise InterruptedError("Puzzle controller exited")

    check_parent()
    limit_reads([args.packet, args.root, args.freeze, args.bridge, args.output,
                 args.output.with_suffix(".json.tmp")])
    policy = read(args.freeze)["split"]
    packet, root = read(args.packet), read(args.root)
    full = load_case(args.packet)
    crop = prefix_case(full)
    assert not packet["names"] and dict(packet["moves"]) == {0: list(range(packet["n"]))}
    assert sum(map(len, crop.crib)) == args.supplied
    stop = args.started + args.cap - 2.0
    last = float("-inf")
    initial_closed, prior, build_seconds = 0, {}, None
    row_receipts, history, lazy = [], [], Counter()
    candidate, first_model, plan = None, None, None
    stage = "stock_build"

    def guard():
        check_parent()
        if awake() >= stop:
            raise Deadline

    with Cadical300() as solver:
        pool, types = stock(solver, crop, root)
        original = pool.formula.counts()
        pieces = Partition(solver, pool, types, policy, guard)

        def publish(status, force=False):
            nonlocal last, prior
            now = awake()
            if not force and now - last < 15:
                return
            check_parent()
            last = now
            current = pieces.snapshot()
            sat = solver.accum_stats()
            sample = dict(seconds=now-args.started, cpu_seconds=process_time(),
                          root_closed=current["root_closed"], root_open=current["root_open"],
                          root_solved=current["root_solved"], leaf_closed=current["leaf_closed"],
                          leaf_open=current["leaf_open"], prefix_classes=current["prefix_models"],
                          conflicts=sat["conflicts"], stage=stage)
            if sample.get("root_closed") != prior.get("root_closed") or force:
                history.append(sample)
            prior = sample
            write(args.output, dict(status=status, stage=stage, stock_cnf=original,
                                    cnf=pool.formula.counts(), build_seconds=build_seconds,
                                    canonical_cnf=pool.formula.family_counts().get("prefix_classes", {}),
                                    canonical_rows=row_receipts, sat=sat, **current,
                                    elapsed=sample["seconds"], cpu_seconds=sample["cpu_seconds"],
                                    initial_root_closed=initial_closed, top_letters=pieces.letters,
                                    partition_finished_s=pieces.partition_seconds,
                                    first_prefix_class_s=first_model, certificate=candidate,
                                    lazy=dict(lazy), history=history, latest=sample, root_plan=plan,
                                    open_frontier=pieces.frontier(),
                                    pieces=[vars(piece) for piece in pieces.pieces.values()]))

        values = model_values(solver)

        def accept(piece):
            nonlocal candidate, first_model
            guard()
            if first_model is None:
                first_model = awake()-args.started
            assert all(lit in values for lit in piece.literals)
            key, pushes, _ = extract(pool, packet, values)
            with_replay = lazy_keys(full, crop, root, key, guard, lazy)
            try:
                witness = next(with_replay, None)
            finally:
                with_replay.close()
            if witness is None:
                pieces.unreadable += 1
                with pool.formula.section("blocking"):
                    pool.block(key, pushes)
                return False
            physical = replay(packet, witness, "L1249")
            guard()
            candidate = dict(witness=witness, path=piece.path, seconds=awake()-args.started,
                             physical=physical)
            return True

        publish("RUNNING", force=True)
        try:
            stage = "stock_partition"
            pieces.partition()
            pieces.partition_seconds = awake() - args.started
            initial_closed = pieces.snapshot()["root_closed"]
            plan = pieces.plans.get(())
            stage = "canonical_build"
            publish("RUNNING", force=True)
            # Keep the historical root cubes, including their order and any
            # propagation closures. Only subsequent search sees the new clauses.
            row_receipts = add_classes(pool, root, guard)
            build_seconds = awake()-args.started
            stage = "search"
            publish("RUNNING", force=True)
            with timed_solver(solver, args.bridge) as (deadline, timed_out):
                deadline(stop)
                while pieces.queue:
                    guard()
                    if pieces.visit(accept, timed_out):
                        break
                    # Record changes at the same point a visit closes a root,
                    # including closures caused by all children of a split.
                    changed = pieces.snapshot()["root_closed"] != prior["root_closed"]
                    publish("RUNNING", force=changed)
        except Deadline:
            publish("TIME_CAP", force=True)
            return
        publish("REPLAY" if candidate else "PREFIX_EXHAUSTED", force=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("packet", "root", "freeze", "bridge", "output"):
        parser.add_argument(path, type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    parser.add_argument("supplied", type=int)
    parsed = parser.parse_args()
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    search(parsed)
