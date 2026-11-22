"""Compare the actual cube literals, refutations and row pins with brute force."""
from collections import Counter
from pathlib import Path
import sys

from cl1466_checks import toy_root
from ds1484_checks import banks, signature
import kn25_1493_eager as eager
from fs1576_cubes import (
    RowAtoms, assumptions, encode, exclude, model_masks, moves_from_masks,
    pin_row, root_masks, split, type_parts,
)
from fs1576_formula import build, checked_key, new_solver
from mp1575_oracles import ambiguous_toy
from rd1572_toys import exhaustive_keys, fixture
from sc1409_replay_io import write


def all_keys(model, solver):
    keys = {}
    while solver.solve():
        key, pushes = eager.decode(model, set(solver.get_model()))
        entry = signature(key["q"], key["T"])
        assert entry not in keys
        keys[entry] = tuple(map(tuple, key["plaintext"]))
        model.block(key, pushes)
    return keys


def audit(case, root, solver, model, letter, legal_key_rows, atoms):
    masks = root_masks(case, root, letter)
    bank = moves_from_masks(masks)
    exact = set(banks(case.n, tuple(case.readers))[letter])
    compatible = {encode(row) for row in exact if all(
        mask & (1 << ((old + 1) % case.n)) for old, mask in zip(row, masks, strict=True))}
    assert len(bank) == len(compatible) and set(bank) == compatible
    assert set(bank) == set(moves_from_masks(model_masks(model.moves[letter])))
    assert legal_key_rows <= compatible
    counts = Counter()
    agenda = list(reversed(list(type_parts(bank))))
    survivors = []
    while agenda:
        part = agenda.pop()
        cube = part.cube
        assigned = set(bank[part.start:part.stop])
        assert assigned == {code for code in bank if cube.contains(code)}
        lits = assumptions(atoms.literals(cube))
        observed = solver.solve(assumptions=lits)
        counts["tested"] += 1
        assert observed == bool(assigned & legal_key_rows)
        if observed:
            assert encode(checked_key(model, solver)["T"][letter]) in assigned
            if part.size == 1:
                survivors.append(bank[part.start])
            else:
                pieces = split(bank, part)
                assert sum(piece.size for piece in pieces) == part.size
                agenda.extend(reversed(pieces))
        else:
            exclude(model.formula, lits)
            counts["discarded_cubes"] += 1
            counts["discarded_rows"] += part.size
    assert set(survivors) == legal_key_rows
    if len(survivors) == 1:
        counts["row_units"] += 1
        pin_row(model.formula, atoms, survivors[0])
    return dict(counts, root_rows=len(bank), surviving_rows=len(survivors))


def run(output):
    trials = []
    for n in (7, 9):
        cases = [fixture(n, index) for index in range(4)] + [ambiguous_toy(n)]
        for index, (seed, case, key) in enumerate(cases):
            root, expected = toy_root(case), exhaustive_keys(case)
            assert signature(key["q"], key["T"]) in expected
            letters = [x for x in range(case.a) if x not in case.moves]
            with new_solver(False) as solver:
                assert all_keys(build(solver, case, root), solver) == expected
            with new_solver(False) as solver:
                model = build(solver, case, root)
                for letter in letters:
                    RowAtoms(model, letter)
                assert all_keys(model, solver) == expected
            with new_solver(False) as solver:
                model = build(solver, case, root)
                row_checks = {letter: audit(case, root, solver, model, letter,
                                           {encode(rows[letter]) for _, rows in expected},
                                           RowAtoms(model, letter))
                              for letter in letters}
                assert all_keys(model, solver) == expected
            trials.append(dict(cards=n, index=index, seed=seed, keys=len(expected), rows=row_checks))
    counts = {field: sum(row[field] if field in row else 0 for trial in trials
                         for row in trial["rows"].values())
              for field in ("tested", "discarded_cubes", "discarded_rows", "row_units")}
    assert counts["discarded_cubes"] > 0 and counts["row_units"] > 0
    write(Path(output), dict(status="PASS", comparisons=3 * len(trials), trials=trials, counts=counts))


if __name__ == "__main__":
    run(sys.argv[1])
