"""Apply full move rows to the frozen synthetic puzzle solver."""
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

import kn25_1493_eager as eager
from ds1484_packets import decrypt, encrypt, legal_row, replay
from sc1409_replay_io import Case, read, write
from sc1409_replay_sat import FALSE, TRUE


def row_literals(encoding, pins):
    """Require the existing inverse literals for the shifted move permutation."""
    size = encoding.case.n
    selected = (
        encoding.moves[letter].inverse[new].get((old + 1) % size, FALSE)
        for letter, row in pins for new, old in enumerate(row)
    )
    return list(dict.fromkeys(lit for lit in selected if lit != TRUE))


def solve(packet, root, output, deadline, limit, invoked, arm, pins, *, started):
    assert eager.SEED == 1409 and arm == "E+P"
    case = eager.load_case(packet)
    pins = read(pins)
    assert all(legal_row(row, letter, case.readers, case.n) for letter, row in pins)
    assumptions = []
    build = eager.build

    class PinnedSolver(eager.Cadical300):
        def solve_limited(self, **kwargs):
            return super().solve_limited(assumptions=assumptions, **kwargs)

    def build_pinned(solver, *args):
        encoding = build(solver, *args)
        if encoding.names is not None:
            assumptions.extend(row_literals(encoding, pins))
        return encoding

    with patch.object(eager, "Cadical300", PinnedSolver), patch.object(eager, "build", build_pinned):
        eager.solve(case, read(root), Path(output), float(deadline), int(limit),
                    started, float(invoked), arm)


def plant_check(packet, root, answer, alternate, output):
    case = eager.load_case(packet)
    key = read(answer)
    assert len(replay(case.packet(), key)) == 1027 and len(case.ciphertext) == 9
    wrong = read(alternate)
    letter, row = wrong["letter"], wrong["row"]
    assert row != key["T"][letter] and legal_row(row, letter, case.readers, case.n)
    wrong_rows = key["T"].copy()
    wrong_rows[letter] = row
    prefix = [body[:body.index(None)] for body in case.crib]
    cipher = [body[:len(known)] for body, known in zip(case.ciphertext, prefix, strict=True)]
    assert decrypt(cipher, key["q"], wrong_rows, case.readers, prefix) == prefix
    with eager.Cadical300() as solver:
        solver.configure({"seed": eager.SEED})
        encoding = eager.build(solver, case, read(root), "E+P")
        solver.set_phases(encoding.formula.phases)
        true = row_literals(encoding, enumerate(key["T"]))
        names = [encoding.names.forward[site][glyph] for site, glyph in enumerate(key["q"])]
        assert FALSE not in true
        assert solver.solve(assumptions=true + names) is True
        extracted, _ = eager.decode(encoding, eager.ProjectedModel(eager.FixedValues(solver)))
        assert extracted == key and solver.solve(assumptions=true) is True
        replace = row_literals(encoding, enumerate(wrong_rows))
        assert FALSE not in replace and solver.solve(assumptions=replace + names) is False
        rows_only = solver.solve(assumptions=replace)
        counts = encoding.formula.counts()
    write(output, dict(status="PASS", planted_rows="SAT", exact_replay_messages=9,
                       wrong_row_with_other_true_key_entries="UNSAT",
                       wrong_row_with_names_free="SAT" if rows_only else "UNSAT",
                       wrong_row_letter=letter, prefix_characters=sum(map(len, prefix)), cnf=counts))


def toy_check(output):
    from cl1466_checks import toy_root
    from ds1484_checks import banks, brute, signature

    rng = Random(153800)
    n, a = 7, 3
    readers = tuple(n * x // a for x in range(a))
    q = rng.sample(list(range(n)), n)
    moves = [list(rng.choice(bank)) for bank in banks(n, readers)]
    names = {site: q[site] for site in range(n - 2)}
    plaintext = [[1, 2, 0, 2], [0, 1, 2]]
    crib = [[1, None, None, None], [0, 1, None]]
    case = Case(n, a, names, {0: list(range(n))}, encrypt(plaintext, q, moves, readers), crib, "-", "-")
    root = toy_root(case)
    keys = brute(case)
    assert signature(q, moves) in keys
    source_keys = rng.sample(sorted(keys), min(12, len(keys)))
    trials = {()}
    for _, rows in source_keys:
        trials.update((((1, rows[1]),), ((2, rows[2]),), ((1, rows[1]), (2, rows[2]))))
    results = []
    for pins in sorted(trials):
        expected = {sig: text for sig, text in keys.items()
                    if all(sig[1][letter] == row for letter, row in pins)}
        actual = {}
        with eager.Cadical300() as solver:
            encoding = eager.build(solver, case, root, "E+P")
            assumptions = row_literals(encoding, pins)
            while solver.solve(assumptions=assumptions):
                key, _ = eager.decode(encoding, eager.ProjectedModel(eager.FixedValues(solver)))
                sig = signature(key["q"], key["T"])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key["plaintext"]))
                name_lits = [encoding.names.forward[site][glyph] for site, glyph in enumerate(key["q"])]
                all_lits = row_literals(encoding, enumerate(key["T"])) + name_lits
                solver.add_clause([-lit for lit in all_lits if lit != TRUE])
        assert actual == expected
        results.append(dict(pins=pins, matching_keys=len(expected)))
    assert len(keys) > 1 and any(row["matching_keys"] < len(keys) for row in results)
    write(output, dict(status="PASS", seed=153800, cards=n, brute_force_keys=len(keys),
                       checked_pin_sets=len(results) - 1, results=results))


if __name__ == "__main__":
    started = eager.awake()
    command, *args = sys.argv[1:]
    if command == "solve":
        solve(*args, started=started)
    elif command == "plant":
        plant_check(*args)
    else:
        assert command == "toy"
        toy_check(*args)
