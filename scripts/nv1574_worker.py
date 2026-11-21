"""Count and solve frozen compact SAT formulas for synthetic deck puzzles."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
from time import process_time
from unittest.mock import patch

from nv1574_runtime import WORK, awake
import kn25_1493_eager as eager
from ck1571_worker import build, count as frozen_count, exhaustive, formula_scope
from ck1571_transport import CheckedCadical
from cl1466_checks import toy_root
from cl1466_engine import load_case
from ds1484_checks import banks, brute, signature
from ds1484_packets import encrypt, replay
from kn25_1493_checks import check_key, extract
from nm1399_run import physical
from nv1574_votes import VotedCadical, first_emission_votes
from sc1409_replay_io import Case, read, write
from sc1409_sat import SEED


def count(packet, root, output):
    frozen_count("compact", packet, root, output)


def keyed(packet, root_path, answer, output):
    started = awake()
    case, root, key = load_case(packet), read(root_path), read(answer)
    assert len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, "compact")
        initial = model.formula.counts()
        check_key(model, solver, key, "eager")
        write(output, dict(status="SAT", replayed_messages=len(case.ciphertext),
                           initial_cnf=initial, final_cnf=model.formula.counts(),
                           awake_seconds=awake() - started, cpu_seconds=process_time()))


def try_voted(case, root, votes, *, max_rounds=None):
    settings = {} if max_rounds is None else {"max_rounds": max_rounds}
    with VotedCadical(votes, **settings) as solver:
        solver.configure({"seed": SEED})
        encoding = build(solver, case, root, "compact")
        solver.set_phases(encoding.formula.phases)
        results = set()
        while (status := solver.solve_limited()) is not False:
            if status is None:
                continue
            key, pushes = extract(encoding, solver, "eager")
            projected = (signature(key["q"], key["T"]), tuple(case.readers),
                         tuple(map(tuple, key["plaintext"])))
            assert projected not in results
            results.add(projected)
            encoding.block(key, pushes)
        return results, solver.vote_receipt()


def toy(output):
    votes, evidence = first_emission_votes(
        7, [[0, 1, 2, 4], [1, 0, 2, 4], [2, 2, 4, 3]],
        [[1, 0, 1, None], [1, 0, 1, None], [None, 1, 1, 0]], [0, 1, 4])
    assert votes == {2: 3}
    assert evidence["slot_clashes"] == {1: [0, 1]}
    assert evidence["first_emissions"][2] == [(0, 2, 3), (1, 2, 3)]
    assert evidence["first_emissions"][4] == [(2, 2, 3)]
    # A single disagreement vetoes a vote even after two matching resets.
    assert first_emission_votes(7, [[0], [0], [0]], [[0], [0], [1]], [0, 1])[0] == {}
    # An untouched card crosses slot zero before its next read.
    assert first_emission_votes(7, [[1, 2], [2, 1]], [[0, None], [None, 2]], [0, 5, 6])[0] == {1: 0}

    rng = Random(1574007)
    rows = []
    for n in (7, 9):
        readers = [n * x // 3 for x in range(3)]
        bank = banks(n, tuple(readers))
        for kind in ("triangle", "two-swaps", "hidden"):
            q = rng.sample(range(n), n)
            moved = {"triangle": 3, "two-swaps": 4, "hidden": 0}[kind]
            moves = [list(range(n)), list(rng.choice([
                row for row in bank[1] if sum(i != j for i, j in enumerate(row)) == moved])),
                list(rng.choice(bank[2]))]
            if kind == "hidden":
                bodies = [[1, 2] for _ in range(9)]
                crib = [[1, None] for _ in bodies]
                free_slots = set((readers[1], (readers[2] + 1) % n, 0))
                if len(free_slots) < 3:
                    free_slots.add(1)
            else:
                openings = [[1, 0, 1, 2, 1, 0], [1, 2, 0, 1, 0], [2, 0, 2, 1, 0, 1]]
                bodies = openings * 3
                crib = bodies
                free_slots = set(rng.sample(range(n), 3))
            case = Case(n, 3, {slot: q[slot] for slot in range(n) if slot not in free_slots},
                        {0: moves[0], 2: moves[2]}, encrypt(bodies, q, moves, readers), crib, "-", "-")
            root = toy_root(case)
            stock, _ = exhaustive(case, root, "stock")
            plain, _ = exhaustive(case, root, "compact")
            forced, _ = exhaustive(case, root, "compact", force_dense=True)
            independent = {(key, tuple(readers), text) for key, text in brute(case).items()}
            assert stock and independent == stock == plain == forced
            actual_votes, _ = first_emission_votes(n, case.ciphertext, case.crib, readers)
            actual, actual_trace = try_voted(case, root, actual_votes)
            assert actual == plain

            # Use a wrong guess within the nominal domain, so it is a real
            # name literal. Exhaustion must drop it instead of ruling out the base.
            fixed_first = case.ciphertext[0][0]
            wrong = next(
                {q[origin]: slot}
                for origin in sorted(free_slots)
                for slot in sorted(free_slots)
                if origin != slot and all(key[0][slot] != q[origin] for key, _, _ in plain)
            )
            wrong_result, wrong_trace = try_voted(case, root, wrong)
            assert wrong_result == plain and wrong_trace["core_rounds"]
            assert any(lit > 1 for event in wrong_trace["core_rounds"] for lit in event["core"])
            # Two incompatible guesses force the one-round control to clear
            # remaining votes even when the first failed core is smaller.
            false_guess = ({fixed_first: next(slot for slot in case.names
                                              if case.names[slot] != fixed_first)}
                           if fixed_first not in wrong else
                           {next(g for g in case.names.values() if g != fixed_first):
                            min(free_slots - set(wrong.values()))})
            forced_result, forced_trace = try_voted(case, root, wrong | false_guess, max_rounds=1)
            assert forced_result == plain and len(forced_trace["core_rounds"]) == 1
            assert forced_trace["core_rounds"][0]["fallback"]
            rows.append(dict(cards=n, kind=kind, keys=len(plain),
                             reset_orders=len({key[0] for key, _, _ in plain}),
                             texts=len({text for _, _, text in plain}),
                             projection_sha256=sha256(json.dumps(sorted(plain)).encode()).hexdigest(),
                             inferred=actual_trace, wrong_in_domain=wrong_trace,
                             forced_fallback=forced_trace))
    assert all(row["reset_orders"] > 1 for row in rows if row["kind"] == "hidden")
    write(output, dict(status="PASS", seed=1574007, rows=rows,
                       key_sets=["brute", "stock", "plain compact", "all-dense compact",
                                 "voted compact", "wrong assumption", "forced fallback"]))


def solve(packet, root_path, output, deadline, invoked):
    started = awake()
    safe = {Path(p).resolve() for p in (packet, root_path, output, output + ".tmp")}

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if ({"generated", "scratch", "raw", "truth"} & set(path.parts)
                    and path not in safe and not path.is_relative_to(WORK / "frozen")):
                raise PermissionError(f"Puzzle search input outside its allowlist: {path}")

    sys.addaudithook(guard)
    case, root = load_case(packet), read(root_path)
    assert not case.names
    votes, _ = first_emission_votes(case.n, case.ciphertext, case.crib, case.readers)
    original_build, original_write = eager.build, eager.write
    first_cpu = None

    solver = None

    def create_solver():
        nonlocal solver
        solver = VotedCadical(votes)
        return solver

    def attached(sink, case, root, arm):
        encoding = original_build(sink, case, root, arm)
        sink.attach(encoding)
        return encoding

    def metered_snapshot(path, snapshot):
        nonlocal first_cpu
        if snapshot["certificates"] and first_cpu is None:
            first_cpu = process_time()
        snapshot.update(voting=solver.vote_receipt(), first_certificate_cpu_seconds=first_cpu)
        original_write(path, snapshot)

    with (formula_scope(case, "compact"),
          patch.object(eager, "Cadical300", create_solver),
          patch.object(eager, "build", attached), patch.object(eager, "write", metered_snapshot)):
        eager.solve(case, root, Path(output), float(deadline), 1, started, float(invoked), "E+P")


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    globals()[action](*args)
