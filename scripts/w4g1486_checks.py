"""Compare guided W4 with exhaustive keys and test full-size row controls."""
from argparse import ArgumentParser
from dataclasses import replace
from pathlib import Path
from random import Random

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from nm1399_run import encrypt
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import awake
from w4c1471_checks import bank, brute, factor_rows, key_id, legal_catalogue, prefix_name_conflict
from w4g1486_engine import GuidedSearch, PhaseSolver, SEED, Sweep
from w4l1473_moves import RUNGS, move_type
from w4r1482_checks import ASSETS, TOY_SEED, TOYS
from w4r1482_engine import build


def slow_target(sweep, text):
    """Direct table scoring at every tried position, independent of rolling codes."""
    target = [list(line) for line in text]
    for line, hidden in zip(target, sweep.model.hidden, strict=True):
        for traversal in (hidden, reversed(hidden)):
            for pos in traversal:
                original, baseline = line[pos], None
                scores = []
                for letter in sweep.choices.tolist():
                    line[pos] = letter
                    terms = sweep.model.terms(line, 5)
                    scores.append(sum(terms[j] for j in hidden if pos <= j < pos + 5))
                    if letter == original:
                        baseline = scores[-1]
                preferred = max(range(len(scores)), key=scores.__getitem__)
                line[pos] = preferred if scores[preferred] > baseline else original
    return target


def run_check(case, root, rung, deadline, guided, prepare):
    started = awake()
    with PhaseSolver() as solver:
        solver.configure({"seed": SEED})
        pool = build(case, root, rung, solver, prepare=prepare)
        search = GuidedSearch(pool, solver, case, rung, None, started, started, None, None, guided)
        search.run_guided(deadline)
        assert search.status in ("EXHAUSTED", "UNSAT"), search.status
        keys = {}
        for row in search.certificates:
            key = row["witness"]
            signature = key_id(key)
            assert signature not in keys
            text = key["plaintext"]
            assert encrypt(case.packet(), key["q"], key["T"], text) == case.ciphertext
            keys[signature] = tuple(map(tuple, text))
        return keys, dict(status=search.status, phase_updates=solver.phase_updates,
                          emission_phases=solver.emission_units, position_phases=solver.position_units)


def toys(output, deadline):
    rng = Random(TOY_SEED)
    n, a = 7, 3
    catalogue = legal_catalogue(n)
    narrow = {row for row in catalogue if move_type(row) in RUNGS["A"]}
    reports = []
    for trial in range(TOYS):
        rung = "A" if trial % 3 == 0 else "C"
        readers = [0, *sorted(rng.sample(range(1, n - 1), a - 1))]
        banks = [bank(n, readers, x, narrow if rung == "A" else catalogue) for x in range(a)]
        q = rng.sample(range(n), n)
        planted = [list(range(n)), *(list(rng.choice(banks[x])) for x in range(1, a))]
        sizes = [rng.randrange(8, 14) for _ in range(1 + trial % 2)]
        lines = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        both_unknown = trial % 6 == 0
        moves = {0: planted[0]} if both_unknown else {0: planted[0], 2: planted[2]}
        names = dict(enumerate(q if both_unknown else q[:3]))
        cipher = encrypt(dict(n=n, a=a, readers=readers), q, planted, lines)
        crib = [[letter if i < 3 or (trial % 4 == 1 and i == len(line) - 2) else None
                 for i, letter in enumerate(line)] for line in lines]
        case = LayoutCase(n, a, names, moves, cipher, crib,
                          str(ASSETS / "lm_en.bin"), str(ASSETS / "S_en.bin"), readers)
        root = toy_root(case)
        sweep = Sweep(case)
        assert sweep.target(lines) == slow_target(sweep, lines), trial
        expected, tested = brute(case, banks)
        base, _ = run_check(case, root, rung, deadline, False, "B")
        guided, metrics = run_check(case, root, rung, deadline, True, "B")
        assert base == expected == guided and key_id(dict(q=q, T=planted)) in guided, trial
        reports.append(dict(toy=trial, rung=rung, keys=len(guided), texts=len(set(guided.values())),
                            brute_keys_tested=tested, key_order_changed=list(base) != list(guided),
                            **metrics))
    assert sum(row["emission_phases"] for row in reports)
    assert sum(row["position_phases"] for row in reports)
    write(output, dict(status="PASS", toys=TOYS, seed=TOY_SEED, case_rows=reports,
                       keys=sum(row["keys"] for row in reports),
                       texts=sum(row["texts"] for row in reports),
                       brute_keys_tested=sum(row["brute_keys_tested"] for row in reports),
                       orders_changed=sum(row["key_order_changed"] for row in reports),
                       exact_key_and_text_sets=True, direct_sweep_checks=TOYS))


def row_control(packet, root, answer, output, deadline):
    case, truth = load_case(packet), read(answer)
    true = truth["T"]
    supplied = replace(case, names=dict(enumerate(truth["q"])), moves=dict(enumerate(true)))
    actual, yes = run_check(supplied, read(root), "C", deadline, True, "B")
    expected = tuple(map(tuple, truth["plaintext"]))
    assert actual == {key_id(truth): expected}
    letter = next(x for line in case.crib for x in line if x not in (0, None))
    wrong = None
    for row, _ in factor_rows(case.n):
        if row == tuple(true[letter]) or any((row[r]+1) % case.n == case.readers[letter] for r in case.readers):
            continue
        proposed = true.copy()
        proposed[letter] = list(row)
        if prefix_name_conflict(case, proposed):
            wrong = proposed
            break
    assert wrong is not None
    counterexample = replace(supplied, moves=dict(enumerate(wrong)))
    assert sum(left != right for left, right in zip(wrong, true, strict=True)) == 1
    cipher = encrypt(case.packet(), truth["q"], wrong, truth["plaintext"])
    assert any(known is not None and left != right
               for a, b, crib in zip(case.ciphertext, cipher, case.crib, strict=True)
               for left, right, known in zip(a, b, crib, strict=True))
    actual, no = run_check(counterexample, toy_root(counterexample), "C", deadline, True, "B")
    assert not actual
    write(output, dict(status="PASS",
                       supplied_key=dict(outcome="SAT", messages=len(expected),
                                         characters=sum(map(len, expected)),
                                         text_sha256=text_hash(expected), after_key_block=yes),
                       wrong_legal_row=dict(outcome="UNSAT", letter=letter, row=wrong[letter],
                                            independent_known_prefix_conflict=True, solver=no)))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("test", choices=("toys", "roundtrip"))
    parser.add_argument("output", type=Path)
    parser.add_argument("deadline", type=float)
    parser.add_argument("inputs", nargs="*", type=Path)
    args = parser.parse_args()
    if args.test == "toys":
        toys(args.output, args.deadline)
    else:
        row_control(*args.inputs, args.output, args.deadline)
