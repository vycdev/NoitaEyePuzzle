"""Widen individual practice move rows using failed assumptions in the stock formula."""
import ctypes
from pathlib import Path
import sys

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import build, witness
from fm1577_worker import limit_reads
from pysat.card import CardEnc, EncType
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues, SEED
from wf1635_search import move_width

INITIAL_WIDTH = 3
FULL_WIDTH = 5


def add_selectors(pool):
    """Each selector guards a bound on the row after the common advance."""
    formula = pool.formula
    selectors = {}
    with formula.section("move_cap_selectors"):
        for letter, move in enumerate(pool.moves):
            diagonal = [arcs.get((site + 1) % pool.n, FALSE)
                        for site, arcs in enumerate(move.inverse)]
            forced = diagonal.count(FALSE)
            displaced = [-lit for lit in diagonal if lit > 1]
            for width in range(INITIAL_WIDTH, FULL_WIDTH):
                bound = width - forced
                if bound >= len(displaced):
                    continue
                selector = formula.fresh()
                selectors[letter, width] = selector
                if bound < 0:
                    formula.add(-selector)
                    continue
                cnf = CardEnc.atmost(displaced, bound=bound, top_id=formula.variables,
                                     encoding=EncType.seqcounter)
                added = max(0, cnf.nv - formula.variables)
                formula.by_family[formula.family]["variables"] += added
                formula.variables += added
                for clause in cnf.clauses:
                    formula.add(-selector, *clause)
    return selectors


def active_selectors(selectors, caps):
    return {selectors[letter, width]: letter for letter, width in enumerate(caps)
            if (letter, width) in selectors}


def search(data, case, deadline=None, publish=lambda _result: None):
    start = awake()
    with move_width(FULL_WIDTH), CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, "W5")
        formula = pool.formula
        stock = formula.counts()
        selectors = add_selectors(pool)
        solver.set_phases(formula.phases)
        values = ProjectedModel(FixedValues(solver))
        built = awake() - start
        caps = [INITIAL_WIDTH] * case.a
        history = []
        certificate = None
        status = "SEARCHING"
        final_full_width = False
        last = start

        def snapshot():
            nonlocal last
            last = awake()
            return dict(status=status, build_seconds=built, elapsed_seconds=last-start,
                        stock_cnf=stock, current_cnf=formula.counts(),
                        sat=solver.accum_stats(), peak_rss_bytes=peak_rss(),
                        caps=caps[:], selectors=len(selectors), core_history=history[:],
                        full_width_unsat=final_full_width, certificate=certificate)

        publish(snapshot())
        while deadline is None or awake() < deadline - .40:
            active = active_selectors(selectors, caps)
            if deadline is None:
                found = solver.solve(assumptions=list(active))
            else:
                solver.conf_budget(240)
                solver.dec_budget(max(12_000, 2*formula.variables))
                found = solver.solve_limited(assumptions=list(active))
            if found is True:
                certificate = witness(pool, values)[0]
                assert all(sum(i != old for i, old in enumerate(row)) <= width
                           for row, width in zip(certificate["T"], caps, strict=True))
                assert replay(data, certificate, "W5") == len(case.ciphertext)
                status = "SAT"
                break
            if found is False:
                core = set(solver.get_core() or ()) if active else set()
                assert core <= active.keys()
                if core:
                    widened = sorted(active[lit] for lit in core)
                    for letter in widened:
                        caps[letter] += 1
                    history.append(dict(seconds=awake()-start, core_rows=widened, caps=caps[:]))
                    publish(snapshot())
                    continue
                if caps != [FULL_WIDTH] * case.a:
                    # Failure independent of the restrictions warrants an explicit
                    # all-width-five solve, including when there were no selectors.
                    caps[:] = [FULL_WIDTH] * case.a
                    history.append(dict(seconds=awake()-start, core_rows=[], caps=caps[:],
                                        base_confirmation=True))
                    publish(snapshot())
                    continue
                assert not active
                final_full_width = True
                status = "UNSAT"
                break
            if awake()-last >= 4:
                publish(snapshot())
        if status == "SEARCHING":
            status = "TIME_CAP"
        result = snapshot()
        publish(result)
        return result


def main(output, deadline, packet):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, output, output.with_suffix(".json.tmp")])
    data = read(packet)
    case = load_case(packet)
    assert not case.names and not case.moves
    assert all(None not in line for line in case.crib)
    search(data, case, deadline, lambda result: write(output, result))


if __name__ == "__main__":
    output, stop, packet = sys.argv[1:]
    main(Path(output), float(stop), Path(packet))
