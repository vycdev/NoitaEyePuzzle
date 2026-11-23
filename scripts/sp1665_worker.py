"""Run one single-threaded practice puzzle search and seal its output."""

import argparse
import ctypes
import os
from pathlib import Path

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from cw1656_worker import timed_solver
from fm1577_worker import limit_reads
from ft1578_runtime import awake, read, write
from nj1606_common import replay
from sp1665_search import Partition, extract, model_values, prefix_case, stock


class Deadline(Exception):
    """The current awake budget expired."""


class SampleBoundary(Exception):
    """A piece's lookahead reached the next pilot sampling point."""


def forecast(early, finish, cap):
    """Extrapolate whole-piece closures after propagation and in the second half."""
    remaining = finish["root_open"]
    if finish["root_solved"]:
        return dict(proceed=True, reason="all-nine replay found", projected_total_s=finish["elapsed"])
    if remaining == 0 and finish["root_total"] > 0:
        return dict(proceed=True, reason="all pieces closed", projected_total_s=finish["elapsed"])
    intervals = ((
        finish["root_closed"] - finish["initial_root_closed"],
        finish["elapsed"] - finish["partition_finished_s"],
    ), (
        finish["root_closed"] - early["root_closed"],
        finish["elapsed"] - early["elapsed"],
    ))
    rates = [closed / seconds for closed, seconds in intervals if seconds > 0]
    rate = min(rates, default=0)
    projected = finish["elapsed"] + remaining / rate if rate > 0 and len(rates) == 2 else None
    return dict(proceed=projected is not None and projected <= cap,
                reason="root closure projection" if projected is not None else "no sustained root closures",
                projected_total_s=projected, initial_and_late_closed_per_minute=[60*x for x in rates],
                minutes_sampled=finish["elapsed"]/60, remaining_roots=remaining)


def search(args):
    def check_parent():
        if os.getppid() != args.parent:
            raise InterruptedError("Puzzle controller exited")

    check_parent()
    paths = [args.packet, args.root, args.freeze, args.bridge, args.output, args.pilot_checkpoint]
    limit_reads(paths + [path.with_suffix(".json.tmp") for path in (args.output, args.pilot_checkpoint)])
    frozen = read(args.freeze)
    policy = frozen["split"]
    data = read(args.packet)
    crop = prefix_case(load_case(args.packet))
    # The archive explicitly supplies row zero, which is fixed by L1249.
    assert not data["names"] and dict(data["moves"]) == {0: list(range(data["n"]))}
    assert sum(map(len, crop.crib)) == args.supplied
    stop = args.started + args.cap - 2.0
    early_stop = args.started + policy["pilot_sample_s"]
    pilot_stop = args.started + policy["pilot_cap_s"]
    early = decision = candidate = None
    start_closed = 0
    stage, last, boundary = "build", float("-inf"), stop
    with Cadical300() as solver:
        pool, types = stock(solver, crop, read(args.root))
        initial = pool.formula.counts()
        build_seconds = awake() - args.started
        values = model_values(solver)

        def guard():
            check_parent()
            if awake() >= stop:
                raise Deadline
            if awake() >= boundary:
                raise SampleBoundary

        pieces = Partition(solver, pool, types, policy, guard)

        def counters():
            return pieces.snapshot() | dict(elapsed=awake()-args.started, initial_root_closed=start_closed,
                                            partition_finished_s=pieces.partition_seconds)

        def publish(status, force=False):
            nonlocal last
            if not force and awake() - last < 15:
                return
            check_parent()
            last = awake()
            summary = dict(status=status, stage=stage, cnf=initial, build_seconds=build_seconds,
                           sat=solver.accum_stats(), **counters(), top_letters=pieces.letters,
                           forecast=decision, certificate=candidate)
            write(args.output, summary | dict(plans={":".join(map(str, path)): plan
                                                     for path, plan in pieces.plans.items()},
                                              open_frontier=pieces.frontier(),
                                              pieces=[vars(piece) for piece in pieces.pieces.values()]))

        def accept(piece):
            nonlocal candidate
            if awake() >= stop:
                raise Deadline
            assert all(lit in values for lit in piece.literals)
            key, pushes, text = extract(pool, data, values)
            if text is None:
                pieces.unreadable += 1
                with pool.formula.section("blocking"):
                    pool.block(key, pushes)
                return False
            key["plaintext"] = text
            replay(data, key, "L1249")
            if awake() >= stop:
                raise Deadline
            candidate = dict(witness=key, path=piece.path, seconds=awake() - args.started)
            return True

        def save_forecast(finish):
            nonlocal decision
            decision = forecast(early or finish, finish, min(args.cap, policy["main_cap_s"]))
            write(args.pilot_checkpoint, dict(status="PASS" if decision["proceed"] else "STOP",
                                              halfway=early, end=finish, **decision))

        publish("RUNNING", force=True)
        try:
            stage = "partition"
            if args.pilot:
                boundary = min(stop, pilot_stop)
            pieces.partition()
            pieces.partition_seconds = awake() - args.started
            start_closed = pieces.snapshot()["root_closed"]
            if args.pilot and pieces.partition_seconds >= policy["pilot_sample_s"]:
                early = counters()
            stage = "pilot" if args.pilot else "search"
            publish("RUNNING", force=True)
            with timed_solver(solver, args.bridge) as (deadline, timed_out):
                while pieces.queue:
                    boundary = stop
                    guard()
                    at = awake()
                    if args.pilot and early is None and at >= early_stop:
                        early = counters()
                    if args.pilot and decision is None and at >= pilot_stop:
                        save_forecast(counters())
                        if not decision["proceed"]:
                            publish("PILOT_STOP", force=True)
                            return
                        stage = "main"
                        publish("RUNNING", force=True)
                    boundary = stop
                    if args.pilot and decision is None:
                        boundary = min(boundary, early_stop if early is None else pilot_stop)
                    deadline(boundary)
                    try:
                        if pieces.visit(accept, timed_out):
                            break
                    except SampleBoundary:
                        # The next iteration publishes the sampling decision.
                        # The interrupted parent still covers its entire cube.
                        boundary = stop
                    publish("RUNNING")
        except SampleBoundary:
            decision = dict(proceed=False, reason="initial partition reached pilot cap", projected_total_s=None)
            write(args.pilot_checkpoint, dict(status="STOP", halfway=early, end=counters(), **decision))
            publish("PILOT_STOP", force=True)
            return
        except Deadline:
            if args.pilot and decision is None and pieces.partition_seconds is not None:
                save_forecast(counters())
            publish("TIME_CAP", force=True)
            return
        if args.pilot and decision is None:
            save_forecast(counters())
        publish("REPLAY" if candidate else "PREFIX_EXHAUSTED", force=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("packet", "root", "freeze", "bridge", "output", "pilot_checkpoint"):
        parser.add_argument(path, type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    parser.add_argument("supplied", type=int)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    search(args)
