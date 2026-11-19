"""Compare complete legal key and text sets before freezing the search order."""
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from nm1399_run import encrypt
from sc1409_replay_io import write
from sc1409_sat import SEED
from w4c1471_checks import bank, brute, key_id, legal_catalogue
from w4c1471_grade import w4_physical
from w4e1476_engine import layout

ASSETS = Path("generated/cg1426/assets")
SEED_TOYS = 14760007
CASES = 24


def exhaust(case, setting):
    root = toy_root(case)
    constructor, args, options, _, _ = layout("C", "adaptive", case, root, setting, None)
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        formula = MeteredFormula(solver)
        pool = constructor(formula, case, root, *args)
        pool.prepare("A")
        solver.set_phases(formula.phases)
        found = {}
        while solver.solve():
            model = {lit for lit in solver.get_model() if lit > 0}
            key, pushes = pool.candidate(model)
            text, failures = pool.trace(key, pushes, model)
            assert not failures
            w4_physical(case.packet(), key, text, case.names, case.moves)
            signature = key_id(key)
            assert signature not in found
            found[signature] = tuple(map(tuple, text))
            # Block a key instead of a text to retain every equivalent key.
            pool.block(key, pushes)
            if setting == "F2":
                pool.rephase_certificate(text)
        observed = pool.topology["w4e_phased_emissions"]
        if setting in {"F1", "F3"} and hasattr(pool, "decision_order"):
            observed = pool.decision_order.branches
        return found, observed


def run(setting, path):
    assert setting in {"F1", "F2", "F3"}
    rng = Random(SEED_TOYS)
    n, a = 7, 3
    catalogue = legal_catalogue(n)
    reports = []
    for trial in range(CASES):
        readers = [0, *sorted(rng.sample(range(1, n - 1), a - 1))]
        banks = [bank(n, readers, x, catalogue) for x in range(a)]
        q = rng.sample(range(n), n)
        planted = [list(range(n)), *(list(rng.choice(banks[x])) for x in range(1, a))]
        sizes = [rng.randrange(7, 14) for _ in range(1 + trial % 2)]
        messages = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        both_unknown = trial % 6 == 0
        moves = {0: planted[0]} if both_unknown else {0: planted[0], 2: planted[2]}
        names = dict(enumerate(q if both_unknown else q[:3]))
        cipher = encrypt(dict(n=n, a=a, readers=readers), q, planted, messages)
        crib = [[letter if i in {0, 1, len(line) // 2} else None
                 for i, letter in enumerate(line)] for line in messages]
        case = LayoutCase(n, a, names, moves, cipher, crib,
                          str(ASSETS / "lm_en.bin"), str(ASSETS / "S_en.bin"), readers)
        brute_keys, tested = brute(case, banks)
        old, _ = exhaust(case, "O0")
        fixed, decisions = exhaust(case, setting)
        assert old == fixed == brute_keys and key_id(dict(q=q, T=planted)) in fixed, trial
        reports.append(dict(toy=trial, keys=len(old), texts=len(set(old.values())),
                            brute_keys_tested=tested, order_observations=decisions))
    assert sum(row["order_observations"] for row in reports) > 0
    write(path, dict(status="PASS", toys=CASES, seed=SEED_TOYS, fix=setting, case_rows=reports,
                     keys=sum(row["keys"] for row in reports), texts=sum(row["texts"] for row in reports),
                     exact_key_and_text_set_equality=True))


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
