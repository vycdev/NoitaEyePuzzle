"""Exhaustive seven-card checks and clamped compatibility on opened en0."""
from dataclasses import replace
from importlib.metadata import version
from pathlib import Path
import os
import sys

from rs1455_common import (ASSETS, CASES, OUT, PYTHON, ROOT, STOCK, WORK, checked, checkpoint,
                           child, copy, setup)
from rs1455_pins import LANE3, VOTE
from sc1409_replay_io import Case, native_input, parse, pin, read, write
from sc1409_replay_sat import awake

SCRIPT = ROOT / "scripts/rs1455_solve.py"
FIXTURES = WORK / "toy"
COUNT = 32


def toy_oracle():
    sys.path.insert(0, str(STOCK))
    import rv1454_toys as oracle
    oracle.ASSETS = ASSETS
    oracle.TOYS = FIXTURES
    return oracle


def toy_set(record, bad=False):
    from cg1426_pool import MeteredFormula
    from pysat.solvers import Cadical300
    from rs1455_model import ReaderPool, root_domains
    from rs1455_solve import checked_physical
    from sc1409_sat import SEED

    n, a, q, rows, ciphertext, hints = record["fixture"]
    pins = {i: x for i, x in enumerate(q) if x >= 0}
    moves = {x: row for x, row in enumerate(rows) if min(row) >= 0}
    crib = [[x if x >= 0 else None for x in line] for line in hints]
    case = Case(n, a, pins, moves, ciphertext, crib, "", "")
    root = root_domains(case, moves=dict(enumerate(rows)))
    keys = set()
    invalid = 0
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        formula = MeteredFormula(solver)
        model = ReaderPool(formula, case, root, force_spaced=bad)
        model.prepare("B")
        initial = formula.counts()
        solver.set_phases(formula.phases)
        while solver.solve():
            assert model.names is not None
            values = {lit for lit in solver.get_model() if lit > 0}
            key, pushes = model.candidate(values)
            text, failures = model.trace(key, pushes, values)
            if failures:
                invalid += 1
                for path, index, partial, glyph in failures:
                    model.extend(path, index + 1)
                    model.explain(key, pushes, path, index, partial, glyph)
                continue
            checked_physical(case.packet(), key, text, pins, moves)
            record = (tuple(map(tuple, text)), tuple(key["q"]), tuple(map(tuple, key["T"])),
                      tuple(key["readers"]))
            assert record not in keys
            keys.add(record)
            model.block_key(key, pushes)
    return keys, dict(cnf=initial, repaired_partial_models=invalid)


def toys(mode, index=None):
    oracle = toy_oracle()
    if mode == "generate":
        oracle.generate()
        return
    records = read(FIXTURES / "fixtures.json")
    assert len(records) == COUNT
    if index is not None:
        indices = (index,)
    else:
        indices = range(COUNT)
    outcomes = []
    for i in indices:
        record = records[i]
        expected = oracle.oracle(record["fixture"], "free")
        actual, detail = toy_set(record)
        assert actual == expected, (i, len(actual), len(expected))
        # One deliberate wrong symmetry constraint must remove a valid key.
        negative = None
        if i == 0:
            wrong, _ = toy_set(record, bad=True)
            assert wrong < expected
            negative = dict(expected=len(expected), with_bad_rule=len(wrong), lost=len(expected-wrong))
        outcomes.append(dict(toy=i, keys=len(actual), texts=len({key[0] for key in actual}),
                             layouts=len({key[3] for key in actual}), set_sha256=oracle.hash_set(actual),
                             false_constraint=negative, **detail))
    write(FIXTURES / ("audit.json" if index is None else f"audit_{index}.json"), outcomes)


def build_root():
    receipt = read(ROOT / "results/satmove83_1408_20261118/STAGE1.json")
    source = WORK / "root_export.cpp"
    original = (ROOT / "scripts/mb1405_decode.cpp").read_text()
    patch = "for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)"
    assert original.count(patch) == 1
    source.write_text(original.replace(patch, "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"))
    source_pin = checked(source, receipt["generated_source"])
    binary = WORK / "root_export"
    built = child(["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                   "-I", ROOT / "scripts", source, "-o", binary], WORK / "compile_root", 120)
    # Mach-O build metadata may vary. The published source hash and an
    # independent historical root-mask replay check the rebuilt program.
    return dict(source=source_pin, binary=pin(binary), child=built)


def export_root(name, target):
    case = parse(target)
    crib = [row[:next((i for i, x in enumerate(row) if x is None), len(row))] for row in case.crib]
    trimmed = replace(case, crib=crib,
                      ciphertext=[row[:len(k)] for row, k in zip(case.ciphertext, crib, strict=True)])
    source, destination = WORK / f"{name}.root-input.txt", WORK / f"{name}.root.json"
    native_input(trimmed, source, 90)
    run = child([WORK / "root_export", source, destination, "root"], WORK / f"root_{name}", 100)
    root = read(destination)
    assert root["status"] == "ROOT_COMPLETE"
    return destination, dict(input=pin(source), output=pin(destination), child=run)


def clamped():
    built = build_root()
    historic, replay = export_root("root_replay", WORK / "historical_en1.txt")
    reference = read(WORK / "historical_en1.root.json")
    assert read(historic)["root_domains"] == reference["root_domains"]
    packet = WORK / "runtime/en0.txt"
    root, exported = export_root("en0", packet)
    records, children = {}, {}
    for mode in ("adaptive", "readers_clamped"):
        out = WORK / f"identity_{mode}.json"
        invoked = awake()
        children[mode] = child([PYTHON, "-B", SCRIPT, "solve", mode, packet, root, out,
                                str(invoked+175), str(invoked), "14"],
                               WORK / f"identity_{mode}", 180)
        records[mode] = read(out)
    fields = ("clause_sha256", "initial_cnf", "current_cnf", "sat", "root_fixed", "fixed",
              "solver_chunks", "topology", "complete_sat_models", "rejected_partial_models",
              "duplicate_text_models", "deepest_model_replay_by_message",
              "learned_path_clause_lengths", "policy", "status")
    assert records["adaptive"]["solver_chunks"] == 14
    for field in fields:
        assert records["adaptive"][field] == records["readers_clamped"][field], field
    return dict(build=built, historical_root=replay, opened_root=exported, children=children,
                identical={f: records["adaptive"][f] for f in fields})


def main():
    setup()
    os.environ["PYTHONPATH"] = os.pathsep.join((str(STOCK), str(ROOT / "scripts")))
    if sys.argv[1:] == ["generate_toys"]:
        toys("generate")
        return
    if sys.argv[1:] == ["test_toys"]:
        toys("test")
        return
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START")
    try:
        protocol = read(VOTE / "PROTOCOL.json")
        fixture_spec = next(p for p in protocol["pins"] if p["path"] == "scripts/rv1454_toys.py")
        fixture = copy(LANE3 / fixture_spec["path"], STOCK / "rv1454_toys.py", fixture_spec)
        generated = child([PYTHON, "-B", __file__, "generate_toys"], WORK / "toy_generation", 75)
        tested = child([PYTHON, "-B", __file__, "test_toys"], WORK / "toy_checks", 240)
        control = clamped()
        sizes = {}
        for case in CASES:
            output = WORK / f"size_{case}.json"
            measured = child([PYTHON, "-B", SCRIPT, "count", "readers_free",
                              WORK / f"runtime/{case}.txt", "-", output],
                             WORK / f"size_{case}", 90)
            sizes[case] = dict(**read(output), child=measured)
        checkpoint("STAGE1", status="PASS", toy_source=fixture, toy_generation=generated,
                   toy_child=tested, toys=read(FIXTURES / "audit.json"),
                   clamped=control, sizes=sizes, versions={k: version(k) for k in ("python-sat", "numpy")})
    except Exception as error:
        checkpoint("STAGE1", status="FAIL", error=repr(error))
        raise


if __name__ == "__main__":
    main()
