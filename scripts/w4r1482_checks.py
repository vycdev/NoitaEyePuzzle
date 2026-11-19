"""Exhaustively compare key, text and repair-window sets on seven-card toys."""
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from lr1434_score import Model
from nm1399_run import encrypt
from sc1409_replay_io import write
from sc1409_replay_sat import awake
from sc1409_sat import SEED
from w4c1471_checks import bank, brute, key_id, legal_catalogue
from w4l1473_moves import RUNGS, move_type
from w4r1482_engine import Search, build, changes_outside, checked_certificate, windows

TOY_SEED = 14820007
TOYS = 24
ASSETS = Path("generated/cg1426/assets")


def exhaust(case, root, rung, use_paths):
    found = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool = build(case, root, rung, solver, add_paths=use_paths, prepare="A")
        while solver.solve():
            values = set(solver.get_model())
            key, pushes = pool.candidate(values)
            text, failures = pool.trace(key, pushes, values)
            assert not failures
            checked_certificate(case, key, text, rung)
            signature = key_id(key)
            assert signature not in found
            found[signature] = tuple(map(tuple, text))
            pool.block(key, pushes)
        clauses = sum(stats.get("clauses", 0)
                      for label, stats in pool.formula.family_counts().items() if label.startswith("w4r_prefix_"))
    return found, clauses


def window_oracle(case, root, rung, expected, path):
    model = Model(case)
    all_texts = sorted(set(expected.values()))
    options = []
    for text in all_texts:
        for width in (2, 4):
            for item in windows(model, text, width, stride=1):
                candidates = {other for other in all_texts
                              if not changes_outside(case, text, other, item[1:])}
                improvement = any(model.score(other) > model.score(text) for other in candidates)
                options.append((improvement, text, item, candidates))
    if not options:
        return None
    # Prefer positive controls with at least one legal improving neighbor.
    improvement, reference, item, candidates = max(options, key=lambda row: (row[0], len(row[3])))
    q, rows = next(key for key, text in expected.items() if text == reference)
    key = dict(q=list(q), T=list(map(list, rows)), plaintext=list(map(list, reference)))
    start = awake()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool = build(case, root, rung, solver, repair=True)
        search = Search(pool, solver, case, rung, path, start, start, 400, True)
        search.remember(key, key["plaintext"], "toy_seed")
        pool.guide(key)
        assumptions = pool.assume_complement(reference, item[1:])
        assert assumptions
        deferred = sum(map(len, pool.deferred_letters.values()))
        found = set()
        while True:
            status, proposal, text = search.next_certificate(start + 12, assumptions, item[1:])
            if status == "EXHAUSTED":
                break
            assert status == "CERTIFICATE", status
            signature = tuple(map(tuple, text))
            assert signature not in found
            found.add(signature)
            pool.block_text(text)
        assert found == candidates - {reference}
        improving = sum(model.score(other) > model.score(reference) for other in found)
        assert bool(improving) == improvement
    # Run the actual accept/reject loop on the same exact, independently counted neighborhood.
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool = build(case, root, rung, solver, repair=True)
        now = awake()
        search = Search(pool, solver, case, rung, path, now, now, 400, True)
        search.remember(key, key["plaintext"], "toy_seed")
        status = search.attempt(item, now + 12)
        assert status == ("IMPROVED" if improvement else "EXHAUSTED")
        if improvement:
            candidate = search.reference["plaintext"]
            assert tuple(map(tuple, candidate)) in candidates
            assert model.score(candidate) > model.score(reference)
        else:
            assert search.reference["plaintext"] == key["plaintext"]
    return dict(legal_alternatives=len(found), improving=improving, accepted=improvement,
                actual_score_rejections=search.attempts[0]["rejected_score"],
                outside_letter_assumptions=len(assumptions), deferred_assumptions=deferred)


def run(output):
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
        expected, tested = brute(case, banks)
        base, _ = exhaust(case, root, rung, False)
        paths, clauses = exhaust(case, root, rung, True)
        assert base == expected == paths and key_id(dict(q=q, T=planted)) in paths, trial
        repair = window_oracle(case, root, rung, expected, output.with_suffix(".stream.json"))
        reports.append(dict(toy=trial, rung=rung, keys=len(paths), texts=len(set(paths.values())),
                            brute_keys_tested=tested, P_clauses=clauses, repair=repair))
    repairs = [row["repair"] for row in reports if row["repair"] is not None]
    assert sum(x["deferred_assumptions"] for x in repairs)
    assert sum(x["accepted"] for x in repairs) and sum(x["actual_score_rejections"] for x in repairs)
    write(output, dict(status="PASS", toys=TOYS, seed=TOY_SEED, case_rows=reports,
                       keys=sum(row["keys"] for row in reports),
                       texts=sum(row["texts"] for row in reports),
                       brute_keys_tested=sum(row["brute_keys_tested"] for row in reports),
                       exact_key_and_text_set_equality=True,
                       R=dict(exact_neighborhoods=len(repairs),
                              legal_alternatives=sum(row["legal_alternatives"] for row in repairs),
                              improved=sum(row["accepted"] for row in repairs),
                              rejected=sum(row["actual_score_rejections"] for row in repairs))))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
