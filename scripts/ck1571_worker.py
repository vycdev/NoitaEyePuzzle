"""Build and check compact and frozen synthetic E+P formulas."""
from contextlib import ExitStack
from pathlib import Path
from random import Random
import sys
from time import process_time
from unittest.mock import patch

from ck1571_runtime import ROOT, WORK, awake, setup

setup()

import kn25_1493_eager as eager
import w4r1482_paths as prefix_paths
from cg1426_pool import peak_rss
from ck1571_transport import CheckedCadical, CompactCopyPool
from cl1466_checks import toy_root
from ds1484_checks import banks, signature
from ds1484_packets import encrypt, legal_row, replay
from kn25_1493_checks import assumptions, extract
from pysat.solvers import Cadical300
from cl1466_engine import load_case
from dt1568_paths import add_prefix_paths
from sc1409_replay_io import Case, read, write
from sc1409_replay_sat import FALSE
from sc1409_sat import SEED
from sc1409_sat import CountOnly


def formula_scope(case, variant):
    stack = ExitStack()
    if case.n > 64:
        stack.enter_context(patch.object(prefix_paths, "add_prefix_paths", add_prefix_paths))
    if variant == "compact":
        from ck1571_transport import compact_layout
        stack.enter_context(patch.object(eager, "compact_layout", compact_layout))
    return stack


def build(sink, case, root, variant):
    with formula_scope(case, variant):
        model = eager.build(sink, case, root, "E+P")
    if isinstance(sink, CheckedCadical):
        sink.attach(model)
    return model


def count(variant, packet, root_path, output):
    case, root = load_case(packet), read(root_path)
    started = awake()
    model = build(CountOnly(), case, root, variant)
    write(output, dict(cnf=model.formula.counts(), families=model.formula.family_counts(),
                       topology=dict(model.topology), build_seconds=awake() - started,
                       build_rss_bytes=peak_rss()))


def local_case(packet):
    case = load_case(packet)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def keyed(variant, packet, root_path, answer, changed, output):
    case, root, truth, mutation = local_case(packet), read(root_path), read(answer), read(changed)
    assert len(replay(case.packet(), truth)) == 1027
    bad_moves = truth["T"].copy()
    x, row = mutation["letter"], mutation["row"]
    assert row != bad_moves[x] and legal_row(row, x, case.readers, case.n)
    bad_moves[x] = row
    assert encrypt(truth["plaintext"], truth["q"], bad_moves, case.readers) != case.ciphertext
    solver_type = CheckedCadical if variant == "compact" else Cadical300
    with solver_type() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, variant)
        initial = model.formula.counts()
        given = assumptions(model, truth)
        assert FALSE not in given
        assert solver.solve(assumptions=given)
        witness, _ = extract(model, solver, "eager")
        assert witness == truth
        given = assumptions(model, dict(q=truth["q"], T=bad_moves))
        # An absent arc maps to the formula's constant-false literal. Even
        # then ask the solver with that literal so this is an actual UNSAT call.
        assert not solver.solve(assumptions=given)
        write(output, dict(plant="SAT", exact_messages=9, wrong_row="UNSAT",
                           wrong_row_all_arcs_admitted=FALSE not in given,
                           wrong_row_letter=x, initial_cnf=initial,
                           final_cnf=model.formula.counts(), topology=dict(model.topology)))


def exhaustive(case, root, variant, force_dense=False):
    solver_type = CheckedCadical if variant == "compact" else Cadical300
    stock_policy = CompactCopyPool.use_direct
    with solver_type() as solver, patch.object(CompactCopyPool, "use_direct",
                                               (lambda self, move: False) if force_dense else stock_policy):
        solver.configure({"seed": SEED})
        model = build(solver, case, root, variant)
        found = set()
        while solver.solve():
            key, pushes = extract(model, solver, "eager")
            projection = (signature(key["q"], key["T"]), tuple(case.readers),
                          tuple(map(tuple, key["plaintext"])))
            assert projection not in found
            found.add(projection)
            model.block(key, pushes)
        return found, dict(model.topology)


def toy(output):
    rng = Random(1571007)
    results = []
    for n in (7, 9):
        readers = tuple(n * x // 3 for x in range(3))
        bank = banks(n, readers)
        for moved in (0, 3, 4):
            moves = [list(range(n)), list(rng.choice(
                [row for row in bank[1] if sum(i != j for i, j in enumerate(row)) == moved])),
                list(rng.choice(bank[2]))]
            text = [[1, 0, 1, 2, 1, 0], [1, 2, 0, 1, 0]]
            crib = [row[:3] + [None] * (len(row) - 3) for row in text]
            q = rng.sample(range(n), n)
            names = {slot: q[slot] for slot in rng.sample(range(n), n - 2)}
            case = Case(n, 3, names, {0: moves[0], 2: moves[2]},
                        encrypt(text, q, moves, readers), crib, "-", "-")
            root = toy_root(case)
            old, stock = exhaustive(case, root, "stock")
            actual, normal = exhaustive(case, root, "compact")
            dense, forced = exhaustive(case, root, "compact", force_dense=True)
            plant = (signature(q, moves), readers, tuple(map(tuple, text)))
            assert old == actual == dense and plant in old
            assert normal["suffix_links"] and forced["compact_swap_links"] > normal["compact_swap_links"]
            results.append(dict(cards=n, moved=moved, projections=len(old),
                                distinct_texts=len({row[2] for row in old}), stock=stock,
                                production=normal, forced_dense=forced))
        # A short underdetermined suffix exercises distinct text projections,
        # while leaving the unused move row and two reset names open.
        for _ in range(60):
            q = rng.sample(range(n), n)
            text, crib = [[1, 2]], [[1, None]]
            moves = [list(range(n)), list(rng.choice(bank[1])), list(rng.choice(bank[2]))]
            case = Case(n, 3, {slot: q[slot] for slot in range(n - 2)}, {0: moves[0], 2: moves[2]},
                        encrypt(text, q, moves, readers), crib, "-", "-")
            root = toy_root(case)
            old, stock = exhaustive(case, root, "stock")
            count = len({row[2] for row in old})
            if count < 2:
                continue
            actual, normal = exhaustive(case, root, "compact")
            assert old == actual
            results.append(dict(cards=n, kind="multiple_texts", projections=len(old),
                                distinct_texts=count, stock=stock, production=normal))
            break
        else:
            raise AssertionError(f"No distinct-text toy at {n}")
    write(output, dict(status="EXHAUSTED_BOTH", seed=1571007, cases=results))


def solve(variant, packet, root_path, output, stop, invoked, limit):
    started = awake()
    safe = {Path(p).resolve() for p in (packet, root_path, output, output + ".tmp")}
    assets = (WORK / "assets").resolve()

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            name = args[0].decode() if isinstance(args[0], bytes) else args[0]
            path = Path(name).resolve()
            if path.is_relative_to(ROOT / "generated") and not (path in safe or path.is_relative_to(assets)):
                raise PermissionError(f"Puzzle solver tried to open an unexported file: {path}")

    sys.addaudithook(guard)
    case, root = local_case(packet), read(root_path)
    original_build, original_write = eager.build, eager.write
    first_cpu = None

    def attached(solver, case, root, arm):
        model = original_build(solver, case, root, arm)
        if isinstance(solver, CheckedCadical):
            solver.attach(model)
        return model

    def metered_snapshot(path, snapshot):
        nonlocal first_cpu
        if snapshot["certificates"] and first_cpu is None:
            first_cpu = process_time()
        snapshot["first_certificate_cpu_seconds"] = first_cpu
        original_write(path, snapshot)

    solver_type = CheckedCadical if variant == "compact" else Cadical300
    with (formula_scope(case, variant), patch.object(eager, "Cadical300", solver_type),
          patch.object(eager, "build", attached), patch.object(eager, "write", metered_snapshot)):
        eager.solve(case, root, Path(output), float(stop), int(limit), started, float(invoked), "E+P")


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"count": count, "keyed": keyed, "toy": toy, "solve": solve}[action](*args)
