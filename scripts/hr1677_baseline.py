"""Reproduce the frozen 1665 practice prefix schedule and measure the surviving cubes."""

import argparse
from dataclasses import asdict
import os
from pathlib import Path
from time import process_time

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from cw1656_worker import timed_solver
from fm1577_worker import limit_reads
from hr1677_common import POLICY, TIMER, build_stock, frequency, planted_literals, row_variables
from ft1578_runtime import awake, read, write
from nj1606_common import replay
from sp1665_search import Partition, extract, model_values, prefix_case


def run(args):
    paths = [args.packet, args.root, args.answer, args.previous, TIMER, args.output,
             args.output.with_suffix(".json.tmp")]
    limit_reads(paths)
    data, truth, reference = map(read, (args.packet, args.answer, args.previous))
    assert reference["root_total"] == 36
    crop = prefix_case(load_case(args.packet))
    assert sum(map(len, crop.crib)) == 960
    full_control = replay(data, truth, "L1249")
    reference_paths = {tuple(p["path"]): p["literals"] for p in reference["open_frontier"]}
    deadline = args.started + args.cap - 2

    def guard():
        if os.getppid() != args.parent:
            raise InterruptedError("Puzzle controller exited")
        if awake() >= deadline:
            raise TimeoutError

    with Cadical300() as solver:
        pool, types, digest = build_stock(solver, crop, read(args.root))
        counts = pool.formula.counts()
        assert counts == reference["cnf"]
        split = Partition(solver, pool, types, POLICY, guard)
        values = model_values(solver)
        row_vars = row_variables(pool, types)
        var_rows = {v: x for x, variables in row_vars.items() for v in variables}
        plant = planted_literals(pool, types, truth)
        history = []
        candidate = None
        last = 0
        initial = None
        target = 34

        def sizes():
            records = []
            for piece in split.frontier():
                ok, trail = solver.propagate(assumptions=piece["literals"])
                implied = {abs(lit) for lit in (*trail, *piece["literals"]) if abs(lit) > 1}
                direct = [dict(literal=lit, row=var_rows.get(abs(lit))) for lit in piece["literals"]]
                records.append(dict(**piece, propagation_consistent=ok, implied_variables=len(implied),
                                    direct_move_literals=direct,
                                    implied_move_variables_by_row={x: len(variables & implied)
                                                                   for x, variables in row_vars.items()},
                                    unassigned_move_variables=sum(len(v - implied) for v in row_vars.values()),
                                    contains_plant=set(piece["literals"]) <= plant))
            return records

        def save(status, force=False):
            nonlocal last
            now = awake()
            stats = split.snapshot()
            if force or now - last >= 20 or not history or history[-1]["root_closed"] != stats["root_closed"]:
                last = now
                row = dict(elapsed=now-args.started, sat=solver.accum_stats(), **stats)
                history.append(row)
                record = dict(status=status, cnf=counts, formula_sha256=digest,
                              clauses_hashed="ordered signed int32 little-endian literals with zero clause terminator",
                              initial_root_closed=initial, partition_finished_s=split.partition_seconds,
                              cpu_seconds=process_time(), history=history, supplied_reads=frequency(crop),
                              physical_control=full_control, certificate=candidate,
                              plans={":".join(map(str, p)): plan for p, plan in split.plans.items()},
                              pieces=[asdict(p) for p in split.pieces.values()],
                              open_frontier=split.frontier(),
                              **row)
                if force and status != "RUNNING":
                    record["open_sizes"] = sizes()
                write(args.output, record)

        def accept(piece):
            nonlocal candidate
            key, pushes, text = extract(pool, data, values)
            if text is None:
                split.unreadable += 1
                pool.block(key, pushes)
                return False
            key["plaintext"] = text
            replay(data, key, "L1249")
            candidate = dict(path=piece.path, witness=key)
            return True

        try:
            split.partition()
            split.partition_seconds = awake() - args.started
            initial = split.snapshot()["root_closed"]
            assert initial == reference["initial_root_closed"]
            expected_roots = [p for p in reference["pieces"] if len(p["path"]) == 1]
            assert [list(split.pieces[tuple(p["path"])].literals) for p in expected_roots] == [
                p["literals"] for p in expected_roots]
            save("RUNNING", True)
            with timed_solver(solver, TIMER) as (arm, hit):
                while split.queue:
                    guard()
                    live = {tuple(p["path"]): list(p["literals"]) for p in split.frontier()}
                    if split.snapshot()["root_closed"] == target and live == reference_paths:
                        save("REPRODUCED", True)
                        return
                    arm(deadline)
                    if split.visit(accept, hit):
                        save("REPLAY", True)
                        return
                    save("RUNNING")
        except TimeoutError:
            save("TIME_CAP", True)
            return
        save("EXHAUSTED", True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "root", "answer", "previous", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    run(parser.parse_args())
