"""Exact fixed-key ending audit and free-key planted satisfiability checks."""

from collections import Counter
import ctypes
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cf1583_worker import transfer
from cg1426_pool import ProjectedModel
from cl1466_engine import load_case
from cp1589_worker import initialize, solve
from fm1577_common import awake, read, replay, write
from gp1581_runtime import pin
from lg1603_runtime import CELLS, ROOT, assert_pin, paths
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues
from sg1601_crib_export import VAULT


def answer_path(cell):
    assert cell in CELLS and not cell.endswith("-shuffle")
    return VAULT / f"sealed/{cell}.answer.json"


def checked_answer(cell):
    path = answer_path(cell)
    receipt = ROOT.with_name("NoitaEyePuzzle-lane3") / "results/w4gatepack_1581_20261122/STAGE1.json"
    assert_pin(path, read(receipt)["answers"][cell])
    return read(path)


def propagate_fixed(packet, key):
    """Walk each message by deck pulls. Every next glyph admits zero or one reader."""
    readers = packet["sites"]
    at = {slot: x for x, slot in enumerate(readers)}
    routes = [[(old+1) % packet["n"] for old in row] for row in key["T"]]
    decoded, errors = [], []
    for m, (body, crib) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        deck, current = key["q"][:], []
        for t, (glyph, known) in enumerate(zip(body, crib, strict=True)):
            slot = deck.index(glyph)
            letter = at.get(slot)
            if letter is None or (known is not None and letter != known):
                errors.append(dict(body=m, position=t, unread_slot=slot, known=known, actual=letter))
                break
            current.append(letter)
            deck = [deck[old] for old in routes[letter]]
        decoded.append(current)
    if errors:
        return None, errors, list(map(len, decoded))
    replay(packet, key | {"plaintext": decoded}, "W4")
    return decoded, errors, list(map(len, decoded))


def fixed(output, cell):
    _, _, path, prefix = paths(cell)
    packet = read(path)
    prior = read(prefix)["certificate"]
    assert prior is not None
    truth = checked_answer(cell)
    replay(packet, truth, "W4")
    text, failures, decoded_lengths = propagate_fixed(packet, prior)
    hidden = [(m, t) for m, line in enumerate(packet["crib"]) for t, known in enumerate(line) if known is None]
    # Compile the exact projection after deterministic fixed-key propagation.
    # Unit constraints encode the unique reader at each live position. Dead
    # walks add an empty clause. Query every projected letter and block models.
    with Cadical300() as solver:
        literals = {}
        for i, (m, t) in enumerate(hidden):
            for x in range(packet["a"]):
                lit = 1 + i * packet["a"] + x
                literals[m, t, x] = lit
                solver.add_clause([lit if text is not None and text[m][t] == x else -lit])
        if text is None:
            solver.add_clause([])
        planted = [literals[m, t, truth["plaintext"][m][t]] for m, t in hidden]
        planted_status = solver.solve(assumptions=planted)
        widths = [{"body": m, "position": t, "letters": [
            x for x in range(packet["a"]) if solver.solve(assumptions=[literals[m, t, x]])]}
                  for m, t in hidden]
        count = 0
        while solver.solve():
            assignment = set(solver.get_model())
            positive = [lit for lit in literals.values() if lit in assignment]
            assert len(positive) == len(hidden)
            solver.add_clause([-lit for lit in positive])
            count += 1
        assert count == int(text is not None)
    write(output, dict(status="PASS", planted_fixed="SAT" if planted_status else "UNSAT",
                       failures=failures, decoded_lengths=decoded_lengths, widths=widths,
                       width_histogram=dict(Counter(len(row["letters"]) for row in widths)),
                       assumption_queries=len(literals), endings=count, exhausted=True,
                       fixed_correct=(sum(x == y for a, b in zip(text, truth["plaintext"], strict=True)
                                          for x, y in zip(a, b, strict=True)) if text is not None else None),
                       answer_pin=pin(answer_path(cell))))


def model_phases(pool, truth):
    """Collect exact witness polarities without adding a key constraint."""
    chosen = {}
    for slot, glyph in enumerate(truth["q"]):
        for value, lit in pool.names.forward[slot].items():
            if abs(lit) > 1:
                chosen[abs(lit)] = lit if value == glyph else -lit
    for row, move in zip(truth["T"], pool.moves, strict=True):
        for new, old in enumerate(row):
            for value, lit in move.inverse[new].items():
                if abs(lit) > 1:
                    chosen[abs(lit)] = lit if value == (old+1) % pool.n else -lit
    for path, text in zip(pool.paths, truth["plaintext"], strict=True):
        deck = truth["q"][:]
        for t, x in enumerate(text):
            state = pool.decks[path[t]]
            for slot, glyph in enumerate(deck):
                for offset, bit in enumerate(state.bits(slot)):
                    lit = bit if glyph >> offset & 1 else -bit
                    if abs(bit) > 1:
                        assert chosen.setdefault(abs(bit), lit) == lit
                    else:
                        assert lit == TRUE
            for candidate, bit in pool.letters[path[t+1]].items():
                lit = bit if candidate == x else -bit
                if abs(bit) > 1:
                    assert chosen.setdefault(abs(bit), lit) == lit
                else:
                    assert lit == TRUE
            row = truth["T"][x]
            deck = [deck[(old+1) % pool.n] for old in row]
    pool.register_bits()
    return list(chosen.values())


def full(output, stop, cell, mode):
    _, _, path, prefix = paths(cell)
    packet, case = read(path), load_case(path)
    prior = read(prefix)["certificate"]
    if mode in ("free", "free-phases", "free-hot"):
        truth = checked_answer(cell)
        replay(packet, truth, "W4")
    else:
        text, _, _ = propagate_fixed(packet, prior)
    with Cadical300() as solver:
        pool = initialize(solver, case)
        if pool.names is None:
            write(output, dict(status="UNSAT", query_statuses=["UNSAT"]))
            return
        if mode in ("free", "free-phases", "free-hot"):
            # The key is unrestricted. Phase preferences give the SAT solver
            # the independently replayed witness as a starting point only.
            preferences = list(transfer(pool, truth)) if mode == "free" else model_phases(pool, truth)
            solver.set_phases(preferences)
            queries = [[pool.letters[pool.paths[m][t+1]][x]
                        for m, line in enumerate(truth["plaintext"])
                        for t, x in enumerate(line) if packet["crib"][m][t] is None]]
        else:
            fixed_lits = list(transfer(pool, prior))
            truth = checked_answer(cell)["plaintext"]
            hidden_truth = [pool.letters[pool.paths[m][t+1]].get(x, FALSE)
                            for m, line in enumerate(truth)
                            for t, x in enumerate(line) if packet["crib"][m][t] is None]
            queries = [fixed_lits, fixed_lits + hidden_truth]
            expected = [text is not None, text == truth]
            options = [(m, t) for m, row in enumerate(packet["crib"]) for t, x in enumerate(row) if x is None]
            for m, t in Random(1603).sample(options, 5):
                edge = pool.paths[m][t+1]
                want = text[m][t] if text is not None else min(pool.letters[edge])
                queries.append(fixed_lits + [pool.letters[edge].get(want, FALSE)])
                expected.append(text is not None)
                other = next((x for x in pool.letters[edge] if x != want), None)
                if other is not None:
                    queries.append(fixed_lits + [pool.letters[edge][other]])
                    expected.append(False)
        projection = ProjectedModel(FixedValues(solver))
        statuses = []
        oracle = "SAT" if mode in ("free", "free-phases", "free-hot") else None
        def publish(status):
            write(output, dict(status=status, mode=mode, query_statuses=statuses, oracle=oracle,
                               used_key_assumptions=mode == "fixed-check", rounds=len(pool.rounds),
                               explicit_planted_query=(statuses[1] if mode == "fixed-check" and len(statuses) > 1
                                                       else None),
                               sat=solver.accum_stats()))
        publish("RUNNING")
        if mode in ("free", "free-hot"):
            # Give the native engine a verified full model before releasing
            # every witness literal. The final call below only assumes text.
            given = list(dict.fromkeys(lit for lit in [*preferences, *queries[0]] if lit != TRUE))
            assert FALSE not in given
            while awake() < stop-12:
                found = solve(solver, pool, given, stop)
                assert found is not False
                if found is True and pool.check(projection) is not None:
                    if mode == "free-hot":
                        solver.set_phases(solver.get_model())
                    break
        for index, query in enumerate(queries):
            assumptions = list(dict.fromkeys(lit for lit in query if lit != TRUE))
            result = "UNSAT" if FALSE in assumptions else "TIME_CAP"
            while result == "TIME_CAP" and awake() < stop-.55:
                found = solve(solver, pool, assumptions, stop)
                if found is False:
                    result = "UNSAT"
                elif found is True:
                    key = pool.check(projection)
                    if key is not None:
                        replay(packet, key, "W4")
                        result = "SAT"
            statuses.append(result)
            if mode == "fixed-check" and result != "TIME_CAP":
                assert (result == "SAT") == expected[index]
            if result == "TIME_CAP":
                break
            publish("RUNNING")
        publish("TIME_CAP" if "TIME_CAP" in statuses else "PASS" if mode == "fixed-check" else statuses[0])


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, cell, mode = sys.argv[1:]
    if mode == "fixed":
        fixed(Path(output), cell)
    else:
        full(Path(output), float(stop), cell, mode)
