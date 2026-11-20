"""Call the byte-identical E+P search loop with a scoped native decision hook."""
from pathlib import Path
import sys

from so1519_base import ROOT, WORK
from so1519_build import NATIVE
from so1519_order import NativeOrder

native_arg = sys.argv.pop(1)
assert native_arg in ("stock", "patched")
sys.path.insert(0, str(WORK / "solver/scripts"))
if native_arg == "patched":
    sys.path.insert(0, str(NATIVE))

import pysolvers
import es1487_engine as engine
from sc1409_sat import FixedValues

assert Path(pysolvers.__file__).is_relative_to(NATIVE) == (native_arg == "patched")
assert Path(engine.__file__).is_relative_to(WORK / "solver/scripts")


def ordered_solve(case, root, output, deadline, cap, started, invoked, order):
    prior_build, prior_write = engine.build, engine.write
    state = None

    def build(solver, *args):
        nonlocal state
        encoding = prior_build(solver, *args)
        if native_arg == "patched":
            state = NativeOrder(FixedValues(solver))
            state.set(encoding, order)
        else:
            assert order == "stock"
        return encoding

    def write(path, record):
        prior_write(path, record | {"decision_order": state.stats() if state else None})

    engine.build, engine.write = build, write
    try:
        engine.solve(case, root, output, deadline, cap, started, invoked, "E+P")
    finally:
        engine.build, engine.write = prior_build, prior_write


def toys(destination):
    from random import Random

    from cl1466_checks import toy_root
    from cl1466_engine import LayoutCase
    from ds1484_checks import banks, brute, signature
    from ds1484_packets import encrypt
    from so1519_order import ORDERS

    rng = Random(1519007)
    results = []
    for trial in range(12):
        n, a = 7, 2 if trial % 3 == 0 else 3
        readers = [n * x // a for x in range(a)]
        slots = list(range(n))
        q = rng.sample(slots, n)
        rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
        supplied = {0: slots} if a == 2 else {0: slots, 1: rows[1]}
        names = {site: q[site] for site in rng.sample(slots, n - (2 if trial % 4 == 0 else 3))}
        if trial % 6 == 5:
            supplied = {0: slots, 2: rows[2]}
            plaintext, crib = [[1, 2]], [[1, None]]
        else:
            used = a - 1 if trial % 4 == 0 else a
            sizes = [19, 24, 21][:2 + trial % 2]
            plaintext = [[rng.randrange(used) for _ in range(size)] for size in sizes]
            crib = [[x if i in (0, 1, 2, 7, len(line) - 3) else None
                     for i, x in enumerate(line)] for line in plaintext]
        case = LayoutCase(n, a, names, supplied, encrypt(plaintext, q, rows, readers), crib, "-", "-", readers)
        root = toy_root(case)
        expected = brute(case)
        assert signature(q, rows) in expected
        texts = {engine.text_hash(row) for row in expected.values()}
        outputs = {}
        for order in ("stock", *ORDERS) if native_arg == "patched" else ("stock",):
            key_set = {}
            with engine.Cadical300() as solver:
                solver.configure({"seed": engine.SEED})
                encoding = engine.build(solver, case, root, "E+P")
                if native_arg == "patched":
                    branch = NativeOrder(FixedValues(solver))
                    branch.set(encoding, order)
                solver.set_phases(encoding.formula.phases)
                while solver.solve():
                    key, pushes = engine.decode(encoding, set(solver.get_model()))
                    sig = signature(key["q"], key["T"])
                    assert sig not in key_set
                    key_set[sig] = tuple(map(tuple, key["plaintext"]))
                    encoding.block(key, pushes)
                assert key_set == expected, (trial, order)
                key_stats = solver.accum_stats()
            target = destination.with_name(f"toy_{trial}_{order}.json")
            start = engine.awake()
            ordered_solve(case, root, target, start + 12, 0, start, start, order)
            result = engine.read(target)
            hashes = [row["text_sha256"] for row in result["certificates"]]
            assert result["status"] == "EXHAUSTED" and result["replay_rejections"] == 0
            assert set(hashes) == texts and len(hashes) == len(texts), (trial, order)
            outputs[order] = dict(hashes=hashes, cnf=result["initial_cnf"], sat=result["sat"],
                                  key_sat=key_stats, decision=result["decision_order"])
        results.append(dict(trial=trial, keys=len(expected), texts=len(texts), orders=outputs))
    assert any(row["keys"] > row["texts"] for row in results)
    assert any(row["texts"] > 1 for row in results)
    engine.write(destination, dict(status="PASS", toys=results))


def supplied(packet, root_path, answer, output, order):
    from es1487_checks import assumptions

    case, root, key = engine.load_case(packet), engine.read(root_path), engine.read(answer)
    values = engine.replay(case.packet(), key)
    assert len(values) == 1027
    with engine.Cadical300() as solver:
        solver.configure({"seed": engine.SEED})
        encoding = engine.build(solver, case, root, "E+P")
        solver.set_phases(encoding.formula.phases)
        fixed = FixedValues(solver)
        decision = None
        if native_arg == "patched":
            decision = NativeOrder(fixed)
            decision.set(encoding, order)
        assumptions_for_key = assumptions(encoding, key, False)
        assert solver.solve(assumptions=assumptions_for_key)
        found, _ = engine.decode(encoding, engine.ProjectedModel(fixed))
        assert found == key
        engine.write(output, dict(status="PASS", order=order, assumptions=len(assumptions_for_key),
                                  exact_messages=len(case.ciphertext), exact_letters=len(values),
                                  cnf=encoding.formula.counts(), families=encoding.formula.family_counts(),
                                  topology=dict(encoding.topology), sat=solver.accum_stats(),
                                  decisions=decision.stats() if decision else None))


if __name__ == "__main__":
    started = engine.awake()
    action, *args = sys.argv[1:]
    if action == "search":
        packet, root, output, deadline, cap, invoked, order = args
        ordered_solve(engine.load_case(packet), engine.read(root), Path(output),
                      float(deadline), int(cap), started, float(invoked), order)
    elif action == "toys":
        toys(Path(args[0]))
    else:
        assert action == "supplied"
        supplied(*args)
