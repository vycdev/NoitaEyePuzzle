"""Enumerate physically replayable texts for a synthetic W4 puzzle."""
from collections import deque
import ctypes
from pathlib import Path
import sys

import numpy as np
from pysat.solvers import Cadical300

from cf1583_worker import prefix_packet, transfer
from cg1426_pool import ProjectedModel, peak_rss
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from sc1409_sat import FixedValues, SEED
from sc1409_replay_sat import TRUE
from wd1579_lazy import LazyMovePool, ROUND_LIMIT


class LetterPhases:
    def __init__(self, path):
        self.table = np.memmap(path, dtype="<f8", mode="r")
        self.offsets = [sum(27**i for i in range(1, order)) for order in range(1, 6)]

    def literals(self, pool, text=None):
        """Prefer the strongest conditional letter using up to four preceding letters."""
        phases = {}
        for message, (path, crib) in enumerate(zip(pool.paths, pool.case.crib, strict=True)):
            history = deque(maxlen=4)
            for i, (edge, known) in enumerate(zip(path[1:], crib, strict=True)):
                if known is not None:
                    history.append(known)
                    continue
                if edge not in phases:
                    choices = pool.letters[edge]
                    code = 0
                    for letter in history:
                        code = 27 * code + letter
                    start = self.offsets[len(history)] + 27 * code
                    phases[edge] = max(choices, key=lambda x: (self.table[start + x], -x))
                history.append(phases[edge] if text is None else text[message][i])
        return [lit if x == preferred else -lit for edge, preferred in phases.items()
                for x, lit in pool.letters[edge].items() if abs(lit) > 1]


def initialize(solver, case):
    solver.configure({"seed": SEED})
    pool = LazyMovePool(solver, case, "W4")
    if pool.names is not None:
        for slot in range(case.n):
            pool.decks[()].bits(slot)
        pool.register_bits()
    solver.set_phases(pool.formula.phases)
    return pool


def solve(solver, pool, assumptions, deadline):
    if deadline is None:
        return solver.solve(assumptions=assumptions)
    solver.conf_budget(240)
    solver.dec_budget(max(12_000, 2 * pool.formula.variables))
    return solver.solve_limited(assumptions=assumptions)


def search(packet, case, prefix, limit, deadline=None, model=None, publish=lambda _: None,
           launch_awake=None):
    """Release failed key assumptions and block every yielded text in one formula."""
    start = awake() if launch_awake is None else launch_awake
    with Cadical300() as solver:
        pool = initialize(solver, case)
        active = {}
        if pool.names is not None:
            if prefix is not None:
                assert replay(prefix_packet(packet), prefix, "W4") == len(case.ciphertext)
                active = transfer(pool, prefix)
            if model is not None:
                solver.set_phases(model.literals(pool))
        values = ProjectedModel(FixedValues(solver))
        initial_assumptions, initial_entries = len(active), sum(map(len, active.values()))
        first_model = None
        build_seconds = awake() - start
        status = "UNSAT" if pool.names is None else "SEARCHING"
        previous, certificates, cores = 0, [], []
        initial_cnf = pool.formula.counts()

        def snapshot():
            nonlocal previous
            previous = awake()
            result = dict(status=status, elapsed_seconds=previous-start, build_seconds=build_seconds,
                          initial_cnf=initial_cnf, current_cnf=pool.formula.counts(),
                          initial_assumptions=initial_assumptions, remaining_assumptions=len(active),
                          assumptions_dropped=initial_assumptions-len(active),
                          key_entries_dropped=initial_entries-sum(map(len, active.values())),
                          core_rounds=cores, refinement_rounds=len(pool.rounds),
                          first_model_seconds=first_model, sat=solver.accum_stats(),
                          text_blocking_clauses=len(pool.blocked), peak_rss_bytes=peak_rss(),
                          certificates=certificates, hint=model is not None)
            publish(result)
            return result

        snapshot()
        while status == "SEARCHING" and (deadline is None or awake() < deadline - .4):
            allow = list(active)
            found = solve(solver, pool, allow, deadline)
            if found is False:
                failed = set(solver.get_core() or ()) if active else set()
                assert failed <= active.keys()
                if failed:
                    for lit in failed:
                        del active[lit]
                    cores.append(dict(seconds=awake()-start, dropped=len(failed), remaining=len(active)))
                else:
                    status = "UNSAT"
                    break
            elif found is True:
                if first_model is None:
                    first_model = awake() - start
                certificate = pool.check(values)
                if certificate is None:
                    if deadline is not None and len(pool.rounds) == ROUND_LIMIT:
                        status = "ROUND_CAP"
                        break
                else:
                    text = certificate["plaintext"]
                    assert replay(packet, certificate, "W4") == len(case.ciphertext)
                    assert pool.text_key(text) not in pool.blocked
                    pool.block_text(text)
                    assert not any(pool.blocked.values())
                    certificates.append(dict(rank=len(certificates)+1, seconds=awake()-start,
                                             peak_rss_bytes=peak_rss(), certificate=certificate))
                    if len(certificates) == limit:
                        status = "K_CAP"
                        break
                    if model is not None:
                        solver.set_phases(model.literals(pool, text))
                    snapshot()
            if awake() - previous >= 4:
                snapshot()
        if status == "SEARCHING":
            status = "TIME_CAP"
        return snapshot()


def forced_positions(packet, case, known_texts, deadline, publish):
    """Prove agreement by querying the disjunction of alternative letters."""
    began = awake()
    reference = known_texts[0]["plaintext"]
    hidden = {(message, t) for message, row in enumerate(case.crib) for t, x in enumerate(row) if x is None}
    forced, witnesses, traces = set(), [], []

    def changes(text):
        return {(m, t) for m, t in hidden if text[m][t] != reference[m][t]}

    ambiguous = set().union(*(changes(key["plaintext"]) for key in known_texts))
    with Cadical300() as solver:
        pool = initialize(solver, case)
        assert pool.names is not None
        for key in known_texts:
            assert replay(packet, key, "W4") == len(case.ciphertext)
        # The reference is one valid key. Its entries are phase preferences only.
        solver.set_phases([lit for lit in transfer(pool, known_texts[0]) if abs(lit) > 1])
        values = ProjectedModel(FixedValues(solver))
        lit_at = {(m, t): pool.letters[pool.paths[m][t+1]][reference[m][t]]
                  for m, t in hidden - ambiguous}
        forced.update(pos for pos, lit in lit_at.items() if lit == TRUE)
        queue = deque([sorted(hidden - ambiguous - forced)])
        last = 0

        def snapshot(final_status):
            nonlocal last
            last = awake()
            row = dict(status=final_status, elapsed_seconds=last-began, forced=sorted(forced),
                       ambiguous=sorted(ambiguous), unresolved=sorted(hidden-forced-ambiguous),
                       queries=traces, witnesses=witnesses, peak_rss_bytes=peak_rss(),
                       refinement_rounds=len(pool.rounds), sat=solver.accum_stats())
            publish(row)
            return row

        snapshot("SEARCHING")
        while queue and awake() < deadline - .4:
            group = [pos for pos in queue.popleft() if pos not in ambiguous and pos not in forced]
            if not group:
                continue
            start = awake()
            cutoff = min(deadline - .4, start + (120 if len(group) > 1 else 90))
            gate = pool.formula.fresh()
            pool.formula.add(-gate, *sorted({-lit_at[pos] for pos in group}))
            outcome = "TIME_CAP"
            while awake() < cutoff:
                found = solve(solver, pool, [gate], deadline)
                if found is False:
                    forced.update(group)
                    outcome = "UNSAT"
                    break
                if found is True:
                    key = pool.check(values)
                    if key is not None:
                        assert replay(packet, key, "W4") == len(case.ciphertext)
                        different = changes(key["plaintext"])
                        assert different.intersection(group) and not different.intersection(forced)
                        ambiguous.update(different)
                        witnesses.append(key)
                        queue.append([pos for pos in group if pos not in ambiguous])
                        outcome = "SAT"
                        break
                if awake() - last >= 5:
                    snapshot("SEARCHING")
            pool.formula.add(-gate)
            traces.append(dict(positions=group, status=outcome, seconds=awake()-start))
            if outcome == "TIME_CAP" and len(group) > 1:
                midpoint = (len(group)+1)//2
                queue.extend((group[:midpoint], group[midpoint:]))
            snapshot("SEARCHING")
        status = "RESOLVED" if forced | ambiguous == hidden else "TIME_CAP" if queue else "QUERY_CAP"
        return snapshot(status)


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, packet, output, deadline, prior, limit, model, start = sys.argv[1:]
    packet, output, prior = map(Path, (packet, output, prior))
    model = None if model == "-" else Path(model)
    limit_reads([packet, output, output.with_suffix(".json.tmp"), prior, model])
    data, case = read(packet), load_case(packet)
    publish = lambda result: write(output, result)
    if mode == "pool":
        prefix = read(prior)["certificate"]
        search(data, case, prefix, int(limit), float(deadline), model=LetterPhases(model) if model else None,
               publish=publish, launch_awake=float(start))
    else:
        assert mode == "forced"
        forced_positions(data, case, read(prior), float(deadline), publish)


if __name__ == "__main__":
    main()
