"""Compare exact group backbones and injected full key sets to brute force."""

from random import Random

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from dc1573_run import proof_units, subset
from dc1573_runtime import awake
from ds1484_checks import banks, brute, signature
from ds1484_packets import encrypt
from kn25_1493_eager import decode
from pysat.solvers import Cadical300
from sc1409_replay_io import write
from sc1409_sat import SEED

# Import the running worker too when it is launched as a script.
from dc1573_worker import add_units, build, prove

SEED_TOY = 1573007


def keys(case, units):
    observed = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, toy_root(case))
        add_units(model, units)
        while solver.solve():
            key, pushes = decode(model, set(solver.get_model()))
            sig = signature(key["q"], key["T"])
            assert sig not in observed
            observed[sig] = tuple(map(tuple, key["plaintext"]))
            model.block(key, pushes)
    return observed


def check_group(group):
    expected = brute(group)
    assert expected
    brute_backbone = set.intersection(*(proof_units(dict(q=q, T=moves), group.moves)
                                        for q, moves in expected))
    receipts = []
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, group, toy_root(group))
        solver.set_phases(model.formula.phases)
        assert solver.solve()
        witness, _ = decode(model, set(solver.get_model()))
        prove(solver, model, witness, awake() + 12, receipts.append)
    last = receipts[-1]
    observed = set(last["proved"])
    assert last["status"] == "EXACT" and observed == brute_backbone
    return observed, dict(keys=len(expected), proved=len(observed), checks=len(last["trace"]))


def run(output):
    rng = Random(SEED_TOY)
    cards, alphabet = 7, 2
    readers = [0, 3]
    deck = list(range(cards))
    bank = banks(cards, tuple(readers))[1]
    results = []
    for kind in (0, 3, 4):
        for repeat in range(2):
            moved = list(rng.choice([row for row in bank if sum(x != y for x, y in enumerate(row)) == kind]))
            q = rng.sample(deck, cards)
            moves = [deck, moved]
            text = [
                [1, 1, *[rng.randrange(alphabet) for _ in range(3 + repeat)]],
                [1, 1, *[rng.randrange(alphabet) for _ in range(4 + repeat)]],
                [0, 1, *[rng.randrange(alphabet) for _ in range(3)]],
            ]
            names = {slot: q[slot] for slot in rng.sample(deck, 2)}
            case = LayoutCase(cards, alphabet, names, {0: deck}, encrypt(text, q, moves, readers),
                              text, "-", "-", readers)
            expected = brute(case)
            assert signature(q, moves) in expected
            group_rows, union = [], set()
            for indices in ((0, 1), (2,)):
                facts, row = check_group(subset(case, indices))
                union.update(facts)
                group_rows.append(row)
            for planted_q, planted_moves in expected:
                assert union <= proof_units(dict(q=planted_q, T=planted_moves), case.moves)
            assert keys(case, []) == keys(case, sorted(union)) == expected
            results.append(dict(planted_move_sites=kind, repeat=repeat, full_keys=len(expected),
                                union_facts=len(union), groups=group_rows,
                                same_exact_key_set=True))
    assert any(row["full_keys"] > 1 for row in results)
    write(output, dict(status="PASS", seed=SEED_TOY, cases=results))
