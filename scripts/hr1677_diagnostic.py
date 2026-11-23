"""Run one answer-free activity probe or one planted-row oracle probe."""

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
from hr1677_split import order_rows
from nj1606_common import replay
from sc1409_replay_sat import FALSE, TRUE
from sp1665_search import extract, model_values, prefix_case


def row_lits(pool, row, letter):
    move = pool.moves[letter]
    literals = [arcs.get((old + 1) % pool.n, FALSE)
                for old, arcs in zip(row, move.inverse, strict=True)]
    assert FALSE not in literals
    return [lit for lit in literals if lit != TRUE]


def slice_solve(solver, pool, assumptions, decision=0):
    solver.conf_budget(POLICY["terminal_conflicts"][min(decision, 2)])
    solver.dec_budget(max(POLICY["decision_floor"], POLICY["decision_factor"] * pool.formula.variables))
    return solver.solve_limited(assumptions=list(assumptions))


def run(args):
    is_oracle = args.answer is not None
    limit_reads([args.packet, args.root, args.piece, args.answer, BRIDGE,
                 args.output, args.output.with_suffix(".json.tmp")])
    data, root, piece = map(read, (args.packet, args.root, args.piece))
    crop = prefix_case(load_case(args.packet))
    # Let a long native propagation return and leave time to seal the probe.
    stop = args.started + args.cap - (4.0 if is_oracle else 2.5)
    truth = read(args.answer) if is_oracle else None
    used_rows = sorted(frequency(crop))
    active_rows = sorted({x for body in truth["plaintext"] for x in body}) if is_oracle else None
    if is_oracle:
        assert active_rows == used_rows
    certificate, first_model = None, None
    other_replays = []
    raw_match, zero_completions = False, None
    found, unreadable = 0, 0
    iterations = 0
    rank = None

    with Cadical300() as solver:
        pool, types, digest = build_stock(solver, crop, root)
        assert digest == piece["formula_sha256"]
        values = model_values(solver)
        constraints = tuple(piece["literals"])
        if is_oracle:
            constraints += tuple(lit for x in args.rows for lit in row_lits(pool, truth["T"][x], x))
        ok, trail = solver.propagate(assumptions=list(constraints))
        assert ok or not is_oracle
        fixed = {abs(lit) for lit in (*constraints, *trail)}
        build_s = awake() - args.started
        probe_start = awake()
        clocked = min(stop, probe_start + args.probe_seconds) if not is_oracle else stop
        status = "TIME_CAP"
        with telemetry(solver, BRIDGE, pool, types, fixed, learn=not is_oracle) as (arm, stopped, counts):
            def save():
                write(args.output, dict(status=status, oracle_only=is_oracle, rows=args.rows, path=piece["path"],
                                        formula_sha256=digest, cnf=pool.formula.counts(), sat=solver.accum_stats(),
                                        spent_awake_s=awake()-args.started, cpu_seconds=process_time(),
                                        build_s=build_s, probe_awake_s=awake()-probe_start,
                                        telemetry=counts() if not is_oracle else None, rank=rank,
                                        prefix_models=found, unreadable_prefix_models=unreadable, visits=iterations,
                                        first_model_awake_s=first_model, certificate=certificate,
                                        other_replays=other_replays,
                                        raw_planted_key=raw_match, inactive_rows_filled=zero_completions))
            last = 0
            arm(clocked)
            while ok and awake() < clocked:
                if os.getppid() != args.parent:
                    raise InterruptedError("Puzzle controller exited")
                verdict = slice_solve(solver, pool, constraints, iterations)
                iterations += 1
                if stopped() == 2:
                    status = "MEMORY_CAP"
                    break
                if verdict is False:
                    status = "EXHAUSTED"
                    break
                if verdict is True:
                    found += 1
                    if first_model is None:
                        first_model = awake() - args.started
                    key, pushes, text = extract(pool, data, values)
                    if is_oracle:
                        active_match = (key["q"] == truth["q"] and
                                        all(key["T"][x] == truth["T"][x] for x in active_rows))
                        if active_match:
                            assert text == truth["plaintext"]
                            missing = [x for x, row in enumerate(key["T"]) if row != truth["T"][x]]
                            assert not set(missing) & set(active_rows)
                            raw_match = not missing
                            zero_completions = missing
                            key["plaintext"] = text
                            replay(data, key, "L1249")
                            witness = dict(key, T=[truth["T"][x] if x in missing else row
                                                  for x, row in enumerate(key["T"])])
                            replay(data, witness, "L1249")
                            certificate = dict(witness=witness, observed_key=key)
                            status = "PLANTED_RAW" if raw_match else "PLANTED_USED_ROWS"
                            break
                        if text is not None:
                            key["plaintext"] = text
                            replay(data, key, "L1249")
                            other_replays.append(key)
                        # This whole projected key differs from the target. No
                        # completion of its unused rows can be the target.
                        blocker = [-pool.names.forward[s][g] for s, g in enumerate(key["q"])
                                   if pool.names.forward[s][g] > 1]
                        blocker.extend(-lit for x in active_rows for lit in row_lits(pool, key["T"][x], x))
                        solver.add_clause(blocker)
                    elif text is not None:
                        key["plaintext"] = text
                        replay(data, key, "L1249")
                        certificate = dict(witness=key)
                        status = "REPLAY"
                        break
                    else:
                        pool.block(key, pushes)
                    unreadable += text is None
                if awake() - last >= 15:
                    last = awake()
                    save()
            if not ok:
                status = "PROPAGATION"
            if not is_oracle:
                row_activity = counts()["unforced_literals_by_row"]
                supplied = frequency(crop)
                rank = order_rows(types, supplied, row_activity)
            save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "root", "piece", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    parser.add_argument("--probe-seconds", type=float, default=300)
    parser.add_argument("--answer", type=Path)
    parser.add_argument("--rows", nargs="*", type=int, default=[])
    run(parser.parse_args())
