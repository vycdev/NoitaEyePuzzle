"""Check the frozen L1249 formulas on opened synthetic keys and tiny toys."""
from dataclasses import replace
import json

from epf1495_common import DIAG, OUT, WORK, check_headroom, checkpoint, entries, historical, port, read, setup, verify

setup()

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel
from cl1466_checks import toy_root
from cl1466_engine import load_case
from ds1484_packets import replay
from epf1495_checks import assumptions, find_wrong, toys
from epf1495_engine_frozen import build, decode
from sc1409_sat import FixedValues, SEED


def check_key(case, root, truth, arm, expected):
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, arm)
        actual = model.formula.counts()
        compare = lambda row: json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
        assert compare(actual) == compare(expected), (arm, actual, expected)
        assert solver.solve(assumptions=assumptions(model, truth, False))
        key, _ = decode(model, ProjectedModel(FixedValues(solver)))
        assert key == {field: truth[field] for field in key}
        assert len(replay(case.packet(), key)) == 1027
        return dict(key="SAT", exact_messages=9, cnf=actual, serialized_counts_equal=True)


def expect(label, arm):
    if label != "sealed_fi1" or arm != "E":
        return historical(label, arm)["initial_cnf"], "1487 compact receipt"
    record = read(verify(historical(label, "E+P")["output"]))
    want = dict(record["initial_cnf"])
    for family, stats in record["initial_families"].items():
        if family.startswith("w4r_prefix_"):
            for field, value in stats.items():
                want[field] -= value
    return want, "1487 initial E+P counts minus archived P family counts"


def check_wrong(case, truth, donor):
    bad, letter, attempt = find_wrong(case, truth, donor)
    partial = replace(case, names=dict(enumerate(truth["q"])),
                      moves={x: row for x, row in enumerate(truth["T"]) if x != letter})
    root = toy_root(partial)
    results = {}
    for arm in ("E", "E+P"):
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = build(solver, partial, root, arm)
            assert solver.solve(assumptions=assumptions(model, truth, False))
            key, _ = decode(model, ProjectedModel(FixedValues(solver)))
            assert key["plaintext"] == truth["plaintext"]
            assert not solver.solve(assumptions=assumptions(model, bad, False))
            results[arm] = "UNSAT"
    return dict(arms=results, known_reads=sum(x is not None for row in case.crib for x in row),
                changed_letter=letter, attempt=attempt)


def stage0():
    check_headroom()
    checkpoint("STAGE0_START", status="RUNNING")
    port()
    paths = entries()
    results = {}
    for label in DIAG:
        check_headroom()
        row = paths[label]
        case, root, truth = load_case(row["clause"]["path"]), read(row["root"]["path"]), read(row["answer"]["path"])
        results[label] = {}
        for arm in ("E", "E+P"):
            counts, source = expect(label, arm)
            results[label][arm] = check_key(case, root, truth, arm, counts) | {"source": source}
        if label == "pilot_fi0":
            fi_case, fi_truth = case, truth
        elif label == "pilot_en1":
            en_truth = truth
    results["dev_fi0"] = results["pilot_fi0"]
    wrong = check_wrong(fi_case, fi_truth, en_truth)
    check_headroom()
    finite = {arm: toys(WORK / "outputs" / f"toys_{arm}.json", fi_case, arm, sizes=(7,))
              for arm in ("E", "E+P")}
    checkpoint("STAGE0", status="PASS", cases=results, wrong_row=wrong, toys=finite,
               full_clause_stream_archive=False, alias={"dev_fi0": "pilot_fi0"})


if __name__ == "__main__":
    stage0()
