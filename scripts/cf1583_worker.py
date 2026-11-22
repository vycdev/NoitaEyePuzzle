"""Single-threaded prefix certification, completion and second-text searches."""
import ctypes
from pathlib import Path
import sys

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from cf1583_pins import cuts_of
from fm1577_common import awake, read, replay, write
from fm1577_encoding import assumptions, build, witness
from fm1577_worker import limit_reads
from pysat.solvers import Cadical300
from sc1409_sat import FixedValues, SEED
from sc1409_replay_sat import TRUE
from wd1579_lazy import LazyMovePool, ROUND_LIMIT


def prefix_packet(packet):
    cuts = cuts_of(packet["crib"])
    return packet | {field: [body[:cut] for body, cut in zip(packet[field], cuts, strict=True)]
                     for field in ("ciphertext", "crib")}


def transfer(pool, key):
    """Label assumptions in the full formula's own variable numbering."""
    coordinates = ([["name", slot, glyph] for slot, glyph in enumerate(key["q"])]
                   + [["move", letter, new, old] for letter, row in enumerate(key["T"])
                      for new, old in enumerate(row)])
    active = {}
    for lit, coordinate in zip(assumptions(pool, key["q"], key["T"]), coordinates, strict=True):
        if lit != TRUE:
            active.setdefault(lit, []).append(coordinate)
    return active


def search(mode, packet, case, prior=None, deadline=None, publish=lambda _: None):
    """With no deadline, check exactness using unbounded toy searches."""
    assert mode in ("prefix", "completion", "second", "plain")
    start = awake()
    constructor = CheckedCadical if mode == "prefix" else Cadical300
    with constructor() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, "W4") if mode == "prefix" else LazyMovePool(solver, case, "W4")
        formula = pool.formula
        active = {}
        if pool.names is not None:
            if mode != "prefix":
                # A tiny, wholly deferred prefix may not have used every
                # reset bit yet. Materialize them before inspecting a model.
                for slot in range(case.n):
                    pool.decks[()].bits(slot)
                pool.register_bits()
            if mode == "completion":
                assert replay(prefix_packet(packet), prior, "W4") == len(case.ciphertext)
                active = transfer(pool, prior)
            elif mode == "second":
                assert replay(packet, prior, "W4") == len(case.ciphertext)
                pool.block_text(prior["plaintext"])
                assert not any(pool.blocked.values())
        solver.set_phases(formula.phases)
        values = ProjectedModel(FixedValues(solver))
        initial = formula.counts()
        initial_pending = len(getattr(pool, "pending", ()))
        initial_assumptions = len(active)
        initial_entries = sum(map(len, active.values()))
        rounds = []
        first_model, certificate = None, None
        status = "UNSAT" if pool.names is None else "SEARCHING"
        build_seconds = awake() - start
        last = 0

        def snapshot():
            nonlocal last
            last = awake()
            refinements = getattr(pool, "rounds", ())
            return dict(mode=mode, status=status, elapsed_seconds=last-start,
                        build_seconds=build_seconds, initial_cnf=initial,
                        current_cnf=formula.counts(), sat=solver.accum_stats(),
                        initial_pending=initial_pending,
                        remaining_pending=len(getattr(pool, "pending", ())),
                        first_candidate_seconds=first_model, peak_rss_bytes=peak_rss(),
                        initial_assumptions=initial_assumptions,
                        initial_assumed_entries=initial_entries,
                        remaining_assumptions=len(active),
                        core_rounds=len(rounds),
                        assumptions_dropped=initial_assumptions-len(active),
                        key_entries_dropped=initial_entries-sum(map(len, active.values())),
                        core_history=rounds, refinement_rounds=len(refinements),
                        refined_edges=sum(row["copies"] for row in refinements),
                        certificate=certificate)

        publish(snapshot())
        while status == "SEARCHING" and (deadline is None or awake() < deadline - .40):
            allow = list(active)
            if deadline is None:
                found = solver.solve(assumptions=allow)
            else:
                solver.conf_budget(240)
                solver.dec_budget(max(12_000, 2*formula.variables))
                found = solver.solve_limited(assumptions=allow)
            changed = False
            if found is False:
                failed = set(solver.get_core() or ()) if active else set()
                assert failed <= active.keys()
                if not failed:
                    status = "UNSAT"
                else:
                    dropped = [dict(literal=lit, entries=active.pop(lit)) for lit in allow if lit in failed]
                    rounds.append(dict(elapsed_seconds=awake()-start, dropped=dropped,
                                       remaining_assumptions=len(active)))
                    changed = True
            elif found is True:
                if first_model is None:
                    first_model = awake() - start
                certificate = witness(pool, values)[0] if mode == "prefix" else pool.check(values)
                if certificate is not None:
                    assert replay(packet, certificate, "W4") == len(case.ciphertext)
                    if mode == "second":
                        assert certificate["plaintext"] != prior["plaintext"]
                    status = "SAT"
                elif len(pool.rounds) == ROUND_LIMIT and deadline is not None:
                    status = "ROUND_CAP"
                changed = True
            if changed or awake()-last >= 4:
                publish(snapshot())
        if status == "SEARCHING":
            status = "TIME_CAP"
        result = snapshot()
        publish(result)
        return result


def main(mode, packet_path, output, stop_at, prior_path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet_path, output, output.with_suffix(".json.tmp"), prior_path])
    packet = read(packet_path)
    case = load_case(packet_path)
    prior = read(prior_path)["certificate"] if prior_path else None
    search(mode, packet, case, prior, stop_at, publish=lambda data: write(output, data))


if __name__ == "__main__":
    mode, packet, output, deadline, prior = sys.argv[1:]
    main(mode, Path(packet), Path(output), float(deadline),
         None if prior == "-" else Path(prior))
