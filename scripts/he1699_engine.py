"""Exact whole-message puzzle search with hidden letters left in the formula."""

import os
from pathlib import Path
import shutil
import sys

from ft1578_runtime import ROOT, awake, read, write

WORK = ROOT / "generated/hiddenengine43_1699"
ASSETS = WORK / "assets"
LEVELS = (2, 8, 32, 128, None)


def proposal(packet, output):
    import numpy as np
    import wt1694_solver as original
    from ss1686_moves import prefix_hits

    case = original.stock.load_case(packet)
    soft = output.with_suffix(".npz")
    stats = original.smooth(case, soft)
    original.BINARY = ASSETS / "rank.dylib"
    with np.load(soft, allow_pickle=False) as data:
        rows, counts = original.NativeRanking().rows(case, data["moves"])
        key = dict(q=data["q"].tolist(), T=[row[0] for row in rows])
    write(output, dict(key, rankings=rows, menu_counts=counts, stats=stats,
                       prefix_hits=prefix_hits(read(packet), key)))


def diagnostic(packet, proposal_path, answer, output):
    import numpy as np
    import wt1694_solver as original
    from ss1686_moves import used_rows

    case = original.stock.load_case(packet)
    packet, guess, truth = read(packet), read(proposal_path), read(answer)
    original.BINARY = ASSETS / "rank.dylib"
    with np.load(proposal_path.with_suffix(".npz"), allow_pickle=False) as data:
        ranks, counts = original.NativeRanking().rows(case, data["moves"], mode=2, target=truth["T"])
    assert counts == guess["menu_counts"]
    assert all((rank == 1) == (before == after)
               for rank, before, after in zip(ranks, guess["T"], truth["T"], strict=True))
    pins = original.pinned_rows(case)
    supplied_used = sorted(used_rows(packet))
    full_used = sorted({x for body in truth["plaintext"] for x in body[:-1]})
    write(output, dict(prefix_hits=guess["prefix_hits"], reset_correct=sum(
        x == y for x, y in zip(guess["q"], truth["q"], strict=True)),
        used_supplied_ranks={x: ranks[x] for x in supplied_used},
        used_whole_message_ranks={x: ranks[x] for x in full_used},
        pin_ranks={x: ranks[x] for x in pins},
        wrong_pins=sum(ranks[x] != 1 for x in pins), iterations=guess["stats"]["iterations"]))


def core(packet, root, proposal_path, output, invoked, cap, parent):
    import wt1694_solver as original
    from cw1656_worker import timed_solver
    from nj1606_common import replay
    from ss1686_worker import Deadline, Search
    from types import SimpleNamespace

    started = awake()
    guard = Search(SimpleNamespace(started=invoked, cap=cap, parent=parent), started)
    data, guess = read(packet), read(proposal_path)
    case = original.stock.load_case(packet)
    rankings = guess["rankings"]
    assert len(rankings) == case.a and original.LEVELS == LEVELS
    assert all(len(rows) == min(count, LEVELS[-2]) and len({tuple(row) for row in rows}) == len(rows)
               and rows[0] == first for rows, count, first in
               zip(rankings, guess["menu_counts"], guess["T"], strict=True))
    pinned = original.pinned_rows(case)
    pins, rounds = set(pinned), []
    state = dict(certificate=None, prefix_hits=guess["prefix_hits"], initial_pins=pinned,
                 rounds=rounds, build_seconds=None)
    with original.solver_for("stock") as solver:
        def snapshot(status, current=None):
            write(output, dict(state, status=status, active_round=current, sat=solver.accum_stats(),
                               elapsed=awake() - invoked, peak_rss_bytes=original.stock.peak_rss()))

        snapshot("BUILDING")
        pool = original.stock.build(solver, case, read(root), "stock")
        state.update(base_cnf=pool.formula.counts(), build_seconds=awake() - started)
        if pool.names is None:
            return snapshot("BASE_ROOT_UNSAT")
        gates = original.Cuts.build(pool, rankings, pinned)
        solver.set_phases(original.key_phases(pool, guess))
        cutoffs = dict.fromkeys(gates.levels, LEVELS[0])
        state.update(restricted_cnf=pool.formula.counts(), cutoffs=cutoffs)
        try:
            with timed_solver(solver, ASSETS / "deadline.dylib") as (deadline, timed_out):
                while True:
                    guard.guard()
                    active = gates.assumptions(cutoffs, pins)
                    begin = awake()
                    last = begin
                    before = solver.accum_stats()["conflicts"]
                    current = dict(number=len(rounds) + 1, before=cutoffs.copy(),
                                   pins_before=sorted(pins), calls=0)
                    snapshot("SEARCHING", current)
                    while True:
                        guard.guard()
                        deadline(guard.stop)
                        solver.conf_budget(240)
                        solver.dec_budget(max(12000, 2 * pool.formula.variables))
                        result = solver.solve_limited(assumptions=list(active))
                        if timed_out():
                            raise Deadline
                        current["calls"] += 1
                        current.update(seconds=awake() - begin,
                                       conflicts=solver.accum_stats()["conflicts"] - before)
                        if result is None:
                            if awake() - last >= 5:
                                snapshot("SEARCHING", current)
                                last = awake()
                            continue
                        if result:
                            key, _ = original.stock.extract(pool, solver, "eager")
                            assert all(m is None or key["T"][x] in rankings[x][:m]
                                       for x, m in cutoffs.items())
                            assert all(key["T"][x] == rankings[x][0] for x in pins)
                            state["physical"] = replay(data, key, "L1249")
                            state["certificate"] = dict(witness=key, seconds=awake() - invoked)
                            rounds.append(dict(current, status="SAT"))
                            return snapshot("REPLAY")
                        core_literals = list(solver.get_core() or [])
                        relaxation = original.relax_core(core_literals, active, cutoffs, pins)
                        rounds.append(dict(current, status="UNSAT", **relaxation))
                        state["pins_after"] = sorted(pins)
                        if not core_literals:
                            return snapshot("UNSAT")
                        snapshot("SEARCHING")
                        break
        except Deadline:
            snapshot("TIME_CAP", locals().get("current"))


def main(job, *args):
    if job == "exec":
        exe = shutil.which(args[0])
        os.execv(exe, [exe, *args[1:]])
    import wt1694_solver as original

    if job in ("proposal", "core"):
        paths = list(map(Path, args if job == "proposal" else args[:4]))
        out = paths[-1]
        allowed = [*paths, out.with_suffix(".json.tmp"), ASSETS / "rank.dylib",
                   ASSETS / "deadline.dylib"]
        if job == "proposal":
            allowed.append(out.with_suffix(".npz"))
        from fm1577_worker import limit_reads

        original.limit_search_reads(allowed)
        limit_reads(allowed)
        if job == "proposal":
            proposal(*paths)
        else:
            core(*paths, float(args[4]), float(args[5]), int(args[6]))
    elif job == "diagnostic":
        diagnostic(*map(Path, args))
    elif job in ("tiny", "known"):
        from he1699_checks import keyed, tiny
        write(Path(args[0]), tiny() if job == "tiny" else keyed(*map(Path, args[1:])))
    else:
        raise ValueError(job)


if __name__ == "__main__":
    main(*sys.argv[1:])
