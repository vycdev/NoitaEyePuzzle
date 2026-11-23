"""Core-guided ranked rows on the frozen L1249 prefix and suffix formulas."""

from pysat.solvers import Cadical300

from cg1689_sat import LEVELS, active_gates, cut_gates, next_cutoffs
from cl1466_engine import load_case
from cw1656_worker import timed_solver
from fm1577_worker import limit_reads
from ft1578_runtime import awake, read, write
from nj1606_common import replay
from sn1674_replay import Replay
from sp1665_search import extract, model_values, prefix_case, stock
from ss1686_worker import Deadline, Search, check_prefix, phases, reject_suffix


def active_core(solver, active):
    """Translate a failed assumption core into only its owning move rows."""
    return sorted(active[lit] for lit in solver.get_core() or [])


def core_guided(args):
    out = args.output
    limit_reads([args.packet, args.root, args.proposal, args.bridge, out, out.with_suffix(".json.tmp")])
    search = Search(args, awake())
    packet = read(args.packet)
    proposal = read(args.proposal)
    rankings = [[entry["row"] for entry in row["top"]] for row in proposal["ranks"]]
    assert len(rankings) == packet["a"]
    assert all(len(rows) == min(row["legal_choices"], LEVELS[-2])
               and len({tuple(move) for move in rows}) == len(rows)
               for rows, row in zip(rankings, proposal["ranks"], strict=True))
    crop = prefix_case(load_case(args.packet))
    traced = Replay(packet)
    cutoffs = [LEVELS[0]] * packet["a"]
    counts = dict(prefix_models=0, suffix_clauses=0, suffix_clause_cells=0)
    rounds = []
    certificate = None
    last = float("-inf")
    with Cadical300() as solver:
        pool, _ = stock(solver, crop, read(args.root))
        base = pool.formula.counts()
        gates = cut_gates(pool, rankings) if pool.names is not None else []
        if gates:
            phases(solver, pool, proposal)
        build_seconds = awake() - search.began

        def snapshot(state, force=True):
            nonlocal last
            if force or awake() - last >= 10:
                last = awake()
                write(out, dict(status=state, elapsed=last - args.started, build_seconds=build_seconds,
                                cnf=base, restricted_cnf=pool.formula.counts(), rounds=rounds,
                                final_cutoffs=cutoffs, certificate=certificate, sat=solver.accum_stats(),
                                **counts))

        snapshot("RUNNING")
        if pool.names is None:
            snapshot("BASE_ROOT_UNSAT")
            return
        values = model_values(solver)
        try:
            with timed_solver(solver, args.bridge) as (deadline, timed_out):
                active = active_gates(gates, cutoffs)
                while True:
                    search.guard()
                    deadline(search.stop)
                    solver.conf_budget(4096)
                    solver.dec_budget(max(12000, 2 * pool.formula.variables))
                    found = solver.solve_limited(assumptions=list(active))
                    if timed_out():
                        raise Deadline
                    if found is False:
                        core = active_core(solver, active)
                        if not core:
                            snapshot("RESTRICTED_EXHAUSTED")
                            return
                        wider = next_cutoffs(cutoffs, core)
                        rounds.append(dict(core_rows=core, before=cutoffs, after=wider,
                                           elapsed=awake() - args.started, conflicts=solver.accum_stats()["conflicts"]))
                        cutoffs = wider
                        active = active_gates(gates, cutoffs)
                        snapshot("RUNNING")
                    elif found is True:
                        counts["prefix_models"] += 1
                        key, pushes, text = extract(pool, packet, values)
                        check_prefix(pool, key)
                        assert all(m is None or row in entries[:m] for row, entries, m in
                                   zip(key["T"], rankings, cutoffs, strict=True))
                        if text is not None:
                            key["plaintext"] = text
                            replay(packet, key, "L1249")
                            certificate = dict(witness=key, seconds=awake() - args.started)
                            snapshot("REPLAY")
                            return
                        width = reject_suffix(pool, traced, key, pushes, values)
                        counts["suffix_clauses"] += 1
                        counts["suffix_clause_cells"] += width
                    snapshot("RUNNING", force=False)
        except Deadline:
            snapshot("TIME_CAP")
