"""Finite exactness checks for transient W4 letter assumptions."""
from argparse import ArgumentParser
from dataclasses import replace
from pathlib import Path
from random import Random

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from nm1399_run import encrypt
from pf1489_assumptions import ExactChecks, build_guarded, release
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import TRUE
from sc1409_sat import SEED
from w4c1471_checks import bank, brute, factor_rows, key_id, legal_catalogue, prefix_name_conflict
from w4r1482_engine import checked_certificate

TOY_SEED = 14890007
TOYS = 24


def filtered(expected, fixes):
    return {key: text for key, text in expected.items()
            if all(text[j][i] == x for j, i, x in fixes)}


def enumerate_keys(case, fixes, deadline):
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool = build_guarded(case, toy_root(case), solver)
        checks = ExactChecks(pool, solver)
        found = {}
        while True:
            status, key, pushes = checks.check(fixes, deadline)
            if status == "UNSAT":
                return found, checks.refinements
            assert status == "SAT", status
            signature = key_id(key)
            assert signature not in found
            found[signature] = tuple(map(tuple, key["plaintext"]))
            pool.block(key, pushes)


def all_assumption_sets(case, expected, hidden):
    """For each legal key, check the full vector and exclude any wrong guard.

    A true vector witnesses any subset of true fixes. The disjunction of the
    wrong guards being impossible excludes every subset with any wrong fix.
    """
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool = build_guarded(case, toy_root(case), solver, prepare="A")
        literals = {(j, i, x): pool.assumption((j, i, x))
                    for j, i in hidden for x in range(case.a)}
        for (q, rows), text in expected.items():
            fixed = {pool.names.forward[i][g] for i, g in enumerate(q)}
            for row, move in zip(rows, pool.moves, strict=True):
                fixed.update(move.inverse[i][(x + 1) % case.n] for i, x in enumerate(row))
            key_lits = sorted(fixed - {TRUE})
            correct = [lit for (j, i, x), lit in literals.items() if x == text[j][i]]
            wrong = [lit for (j, i, x), lit in literals.items() if x != text[j][i]]
            assert solver.solve(assumptions=key_lits + correct)
            guard = pool.formula.fresh()
            pool.formula.add(-guard, *wrong)
            assert solver.solve(assumptions=key_lits + [guard]) is False
        return len(expected)


def toys(output, deadline):
    rng = Random(TOY_SEED)
    n, a = 7, 3
    catalogue = legal_catalogue(n)
    reports = []
    for trial in range(TOYS):
        readers = [0, *sorted(rng.sample(range(1, n - 1), a - 1))]
        banks = [bank(n, readers, x, catalogue) for x in range(a)]
        q = rng.sample(range(n), n)
        planted = [list(range(n)), *(list(rng.choice(banks[x])) for x in range(1, a))]
        lengths = [rng.randrange(10, 15) for _ in range(1 + trial % 2)]
        lines = [[rng.randrange(a) for _ in range(size)] for size in lengths]
        both_unknown = trial % 6 == 0
        moves = {0: planted[0]} if both_unknown else {0: planted[0], 2: planted[2]}
        names = dict(enumerate(q if both_unknown else q[:3]))
        cipher = encrypt(dict(n=n, a=a, readers=readers), q, planted, lines)
        crib = [[x if i < 3 or (trial % 4 == 1 and i == len(line) - 2) else None
                 for i, x in enumerate(line)] for line in lines]
        case = LayoutCase(n, a, names, moves, cipher, crib, "", "", readers)
        hidden = [(j, i) for j, line in enumerate(crib) for i, x in enumerate(line) if x is None]
        expected, tested = brute(case, banks)
        assert key_id(dict(q=q, T=planted)) in expected
        actual, refinements = enumerate_keys(case, [], deadline)
        assert actual == expected, trial
        proofs = all_assumption_sets(case, expected, hidden)
        correct = [(j, i, lines[j][i]) for j, i in hidden[-5:]]
        j, i, x = correct[-1]
        impossible = (j, i, (x + 1) % a)
        wrong = correct + [impossible]
        mixed = correct[:-1] + [impossible]
        matched_sizes = []
        for fixes in (correct, wrong, mixed):
            found, extra = enumerate_keys(case, fixes, deadline)
            refinements += extra
            assert found == filtered(expected, fixes), (trial, fixes)
            matched_sizes.append(len(found))
        with Cadical300() as solver:
            pool = build_guarded(case, toy_root(case), solver)
            checks = ExactChecks(pool, solver)
            status, core, _ = checks.check(wrong, deadline)
            assert status == "UNSAT" and impossible in core and not filtered(expected, core)
            confidence = {fix: 1.0 for fix in correct} | {impossible: 0.0}
            dropped = release(wrong, core, confidence)
            assert dropped == impossible and release(correct, [impossible], confidence) is None
            status, key, _ = checks.check(correct, deadline)
            assert status == "SAT" and key_id(key) in filtered(expected, correct)
            refinements += checks.refinements
        reports.append(dict(trial=trial, brute_keys_tested=tested, legal_keys=len(expected),
                            distinct_texts=len(set(expected.values())), all_subset_proofs=proofs,
                            matched_sizes=matched_sizes, lazy_refinements=refinements,
                            wrong_fix_in_core=True, recovered_after_release=True))
    assert sum(row["lazy_refinements"] for row in reports) > 0
    write(output, dict(status="PASS", seed=TOY_SEED, cases=reports))


def full_size(packet, root, archive, output, deadline):
    case = load_case(packet)
    witness = read(archive)["certificates"][0]["witness"]
    checked_certificate(case, witness, witness["plaintext"], "C")
    q, rows = witness["q"], witness["T"]
    supplied = replace(case, names=dict(enumerate(q)), moves=dict(enumerate(rows)))
    fixes = [(j, i, x) for j, line in enumerate(witness["plaintext"])
             for i, x in enumerate(line) if case.crib[j][i] is None]
    with Cadical300() as solver:
        model = build_guarded(supplied, read(root), solver)
        status, found, _ = ExactChecks(model, solver).check(fixes, deadline)
        assert status == "SAT" and found == witness
    letter = next(x for line in case.crib for x in line if x not in (0, None))
    wrong_rows = rows.copy()
    for row, _ in factor_rows(case.n):
        if row == tuple(rows[letter]) or any((row[r]+1) % case.n == case.readers[letter]
                                            for r in case.readers):
            continue
        wrong_rows[letter] = list(row)
        if prefix_name_conflict(case, wrong_rows):
            break
    else:
        raise AssertionError("No legal wrong row with an independent prefix contradiction")
    wrong_case = replace(supplied, moves=dict(enumerate(wrong_rows)))
    with Cadical300() as solver:
        model = build_guarded(wrong_case, toy_root(wrong_case), solver)
        status, core, _ = ExactChecks(model, solver).check([], deadline)
        assert status == "UNSAT" and core == []
    write(output, dict(status="PASS", supplied=dict(status="SAT", messages=len(case.crib),
                       letters_fixed=len(fixes), text_sha256=text_hash(witness["plaintext"])),
                       wrong_row=dict(status="UNSAT", letter=letter, row=wrong_rows[letter],
                                      independent_prefix_conflict=True)))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("test", choices=("toys", "full"))
    parser.add_argument("output", type=Path)
    parser.add_argument("deadline", type=float)
    parser.add_argument("inputs", nargs="*", type=Path)
    args = parser.parse_args()
    if args.test == "toys":
        toys(args.output, args.deadline)
    else:
        full_size(*args.inputs, args.output, args.deadline)
