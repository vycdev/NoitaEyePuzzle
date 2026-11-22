"""One timed child for arm exactness, planted-key checks, or W4 search."""
import ctypes
import os
from pathlib import Path
import sys

from cl1466_engine import load_case
from fm1577_common import awake, read, write
from fm1577_worker import limit_reads
from kp1592_arms import add_arm, canonicalize, clues, matches, physical
from pysat.solvers import Cadical300
from sc1409_sat import SEED
from sl1588_encoding import SlotEncoding
from wt1586_runtime import resident


def keyed_case(solver, pool, arm, packet, answer_path):
    planted = read(answer_path)
    q, rows = planted["q"], planted["T"]
    hint = clues(arm, q, rows)
    add_arm(pool, arm, hint)
    literal = solver.solve(assumptions=pool.assumptions(q, rows))
    if arm == "S":
        normalized_q, normalized_rows = canonicalize(pool.case, q, rows)
        changed = (normalized_q, normalized_rows) != (q, rows)
        assert literal == (not changed)
        q, rows = normalized_q, normalized_rows
        assert solver.solve(assumptions=pool.assumptions(q, rows))
    else:
        assert literal
    recovered = pool.witness(set(solver.get_model()))
    assert recovered["q"] == q and recovered["T"] == rows
    assert matches(pool.case, arm, hint, q, rows)
    return dict(status="PASS", original_key_satisfies=literal, canonical_key_satisfies=True,
                clues=0 if hint is None else len(hint), replay=physical(packet, recovered))


def trial(mode, arm, packet_path, hint_path, output, started, cap):
    limit_reads([packet_path, hint_path, output, output.with_suffix(".json.tmp")])
    if mode == "toys":
        from kp1592_toys import run

        write(output, dict(status="PASS", tests=run(), elapsed=awake()-started))
        return

    case, packet = load_case(packet_path), read(packet_path)
    with Cadical300() as solver:
        begin = awake()
        solver.configure({"seed": SEED})
        pool = SlotEncoding(solver, case, "route")
        base = pool.formula.counts()
        if mode == "keyed":
            result = keyed_case(solver, pool, arm, packet, hint_path)
            write(output, dict(result, initial_cnf=base, final_cnf=pool.formula.counts(),
                               sat=solver.accum_stats(), elapsed=awake()-started))
            return

        assert mode == "search"
        hint = read(hint_path) if hint_path else None
        add_arm(pool, arm, hint)
        solver.set_phases(pool.formula.phases)
        built = awake() - begin
        snapshot = dict(initial_cnf=base, final_cnf=pool.formula.counts(),
                        build_seconds=built, topology=dict(pool.topology),
                        load_rss_bytes=resident(os.getpid()))

        def save(status, **fields):
            write(output, dict(snapshot, status=status, elapsed=awake()-started,
                               sat=solver.accum_stats(), **fields))

        if pool.names is None:
            save("UNSAT_ROOT")
            return
        last = awake()
        save("SEARCHING")
        while awake() < started + cap - .35:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * base["variables"]))
            found = solver.solve_limited()
            if found is True:
                first_model = awake() - started
                recovered = pool.witness(set(solver.get_model()))
                try:
                    assert matches(case, arm, hint, recovered["q"], recovered["T"])
                    verification = physical(packet, recovered)
                except (AssertionError, KeyError, ValueError, TypeError) as error:
                    save("SOUNDNESS_ALARM", diagnostic=repr(error))
                    return
                save("SAT", certificate=recovered, replay=verification, first_model_seconds=first_model)
                return
            if found is False:
                save("UNSAT")
                return
            if awake() - last >= 4:
                save("SEARCHING")
                last = awake()
        save("TIME_CAP")


def path_or_none(word):
    return None if word == "-" else Path(word)


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, arm, packet, hint, output, start, cap = sys.argv[1:]
    trial(mode, arm, path_or_none(packet), path_or_none(hint), Path(output), float(start), float(cap))
