"""Run the frozen answer-free row split against one 37-card practice packet."""

import argparse
import os
from pathlib import Path
from time import process_time

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from fm1577_worker import limit_reads
from ft1578_runtime import awake, read, write
from hr1677_activity import telemetry
from hr1677_common import BRIDGE, POLICY, build_stock, frequency
from hr1677_diagnostic import slice_solve
from hr1677_split import RowPartition, order_rows
from nj1606_common import replay
from sp1665_search import extract, model_values, prefix_case


def run(args):
    inputs = [args.packet, args.root, args.rule, args.resume, BRIDGE, args.output,
              args.output.with_suffix(".json.tmp")]
    limit_reads(inputs)
    data, rule = read(args.packet), read(args.rule)
    crop = prefix_case(load_case(args.packet))
    assert sum(map(len, crop.crib)) == 960
    previous = read(args.resume) if args.resume else None
    supplied = frequency(crop)
    stop = args.started + args.cap - 2.0
    status, stage = "RUNNING", "stock"
    candidate = None
    history, applied, profiles, targets = [], [], [], []
    initial_closed = None
    last, last_token = 0, None
    memory_stop = False

    def guard():
        if os.getppid() != args.parent:
            raise InterruptedError("Puzzle controller exited")
        if awake() >= stop:
            raise TimeoutError

    with Cadical300() as solver:
        pool, types, digest = build_stock(solver, crop, read(args.root))
        counts = pool.formula.counts()
        values = model_values(solver)
        partition = RowPartition(solver, pool, types, POLICY, guard)

        def save(force=False):
            nonlocal last, last_token
            now = awake()
            stats, subtrees = partition.snapshot(), partition.subtrees(targets)
            token = (stage, stats["root_closed"], stats["leaf_closed"], stats["prefix_models"])
            if force or token != last_token or now-last >= 20:
                last, last_token = now, token
                row = dict(elapsed=now-args.started, stage=stage, sat=solver.accum_stats(),
                           **stats, target_subtrees=subtrees)
                history.append(row)
                write(args.output, dict(status=status, formula_sha256=digest, cnf=counts,
                                        initial_root_closed=initial_closed, cpu_seconds=process_time(),
                                        history=history, ranked_splits=applied, profiles=profiles,
                                        certificate=candidate, **row, **partition.export()))

        def accept(piece):
            nonlocal candidate
            guard()
            assert all(lit in values for lit in piece.literals)
            key, pushes, text = extract(pool, data, values)
            if text is None:
                partition.unreadable += 1
                pool.block(key, pushes)
                return False
            key["plaintext"] = text
            replay(data, key, "L1249")
            guard()
            candidate = dict(path=piece.path, witness=key, seconds=awake() - args.started)
            return True

        def visit(until):
            nonlocal memory_stop
            with telemetry(solver, BRIDGE, pool, types) as (arm, stopped, _):
                while partition.queue and awake() < until:
                    guard()
                    arm(until)
                    if partition.visit(accept, lambda: bool(stopped())):
                        break
                    if stopped() == 2:
                        memory_stop = True
                        return
                    save()

        def profile(piece, seconds):
            nonlocal memory_stop
            before = solver.accum_stats()["conflicts"]
            okay, trail = partition.propagate(piece.literals)
            if not okay:
                piece.status = "propagation"
                partition.proofs["propagation"] += 1
                return None
            fixed = {abs(lit) for lit in (*piece.literals, *trail)}
            start = awake()
            finish = min(stop, start + seconds)
            with telemetry(solver, BRIDGE, pool, types, fixed, learn=True) as (arm, stopped, counters):
                arm(finish)
                attempts = 0
                while awake() < finish:
                    guard()
                    verdict = slice_solve(solver, pool, piece.literals, attempts)
                    attempts += 1
                    if stopped() == 2:
                        memory_stop = True
                        break
                    if verdict is False:
                        partition.close(piece)
                        break
                    if verdict is True:
                        partition.model_count += 1
                        if accept(piece):
                            piece.status = "solved"
                            break
                    save()
                hist = counters()
            profiles.append(dict(path=piece.path, seconds=awake()-start, attempts=attempts,
                                 conflicts=solver.accum_stats()["conflicts"]-before, **hist))
            return order_rows(types, supplied, hist["unforced_literals_by_row"])

        try:
            if previous:
                assert digest == previous["formula_sha256"] == rule["pilot_formula_sha256"]
                assert previous["status"] in {"REPRODUCED", "TIME_CAP"}
                partition.reload(previous)
                initial_closed = partition.snapshot()["root_closed"]
                targets = [tuple(piece["path"]) for piece in partition.frontier()
                           if ":".join(map(str, piece["path"])) in rule["pilot_ranks"]]
                assert {":".join(map(str, path)) for path in targets} == set(rule["pilot_ranks"])
                save(True)
                stage = "row_split"
                for path in targets:
                    ranked = rule["pilot_ranks"][":".join(map(str, path))]
                    applied.append(partition.split_row(partition.pieces[path], ranked))
                    save(True)
            else:
                partition.partition()
                initial_closed = partition.snapshot()["root_closed"]
                save(True)
                visit(min(stop, args.started + rule["fresh_stock_awake_s"]))
                if not candidate and not memory_stop:
                    frontier = partition.frontier()
                    ranked = sorted(frontier, key=lambda p: (-p["visits"], -len(p["path"]), p["path"]))
                    targets = [tuple(piece["path"]) for piece in ranked[:rule["target_pieces"]]]
                    stage = "row_split"
                    for path in targets:
                        piece = partition.pieces[path]
                        if piece.status not in {"open", "terminal"}:
                            continue
                        ranking = profile(piece, rule["activity_seconds"])
                        if candidate or memory_stop:
                            break
                        if ranking is not None and piece.status in {"open", "terminal"}:
                            applied.append(partition.split_row(piece, ranking))
                            save(True)
            if not candidate and not memory_stop:
                stage = "search"
                visit(stop)
        except TimeoutError:
            pass
        finally:
            if candidate:
                status = "REPLAY"
            elif memory_stop:
                status = "MEMORY_CAP"
            elif not partition.snapshot()["leaf_open"] and partition.roots:
                status = "PREFIX_EXHAUSTED"
            else:
                status = "TIME_CAP"
            save(True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "root", "rule", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    parser.add_argument("--resume", type=Path)
    run(parser.parse_args())
