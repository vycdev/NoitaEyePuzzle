"""Check physical replay, frozen C1 pins, and satisfiability of opened puzzle keys."""
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from ds1484_packets import decrypt, replay
from es1487_checks import assumptions, find_wrong
from es1487_engine import build, decode
from lg1522_common import COPY, LABELS, LONG, PLAN, THRESHOLDS, WORK, checkpoint, python, run_child, setup
from lb1394_common import LENGTHS, PREFIXES, awake
from sc1409_replay_io import pin, read, verify, write
from sc1409_sat import FALSE, TRUE, SEED


def get_case(label):
    plan = read(PLAN)
    entry = plan["cases"][label]
    return (load_case(COPY / entry["clause"]["path"]), read(COPY / entry["root"]["path"]),
            read(COPY / entry["answer"]["path"]) if entry["answer"] else None)


def c1_pins():
    frozen = read(COPY / LONG / "GATE_FREEZE.json")
    reference = read(Path("results/known25_1493_20261120/FREEZE.json"))
    scoring = read(THRESHOLDS)
    assert verify(frozen["C1_thresholds"]) == verify(read(PLAN)["C1"])
    names = {"scripts/lr1434_score.py", "scripts/cn1420_stages.py", "scripts/lb1394_common.py",
             scoring["scoring_rule"]["guard"]["path"]}
    checked = {}
    for source in (frozen["solver_stack"], scoring["sources"], reference["deps"]):
        for item in source:
            if item["path"] in names:
                observed = verify(item)
                assert observed == checked.setdefault(item["path"], observed), item
    checked[scoring["scoring_rule"]["guard"]["path"]] = verify(scoring["scoring_rule"]["guard"])
    assert names == set(checked)
    guard = read(scoring["scoring_rule"]["guard"]["path"])["cutoffs"]["worst_message"]
    assert scoring["scoring_rule"]["thresholds"] == guard
    assert scoring["scoring_rule"]["floor"] == -2.46
    assets = [verify(item) for item in frozen["score_assets"]]
    assert assets == scoring["score_assets"]
    return dict(threshold_manifest=verify(frozen["C1_thresholds"]), thresholds=guard,
                code_and_guard=list(checked.values()), score_assets=assets)


def frame(label, case):
    archived = read(COPY / read(PLAN)["cases"][label]["archived_packet"]["path"])
    assert case.packet() == {key: archived[key] for key in case.packet()}
    assert (case.n, case.a, case.names, case.moves) == (31, 27, {}, {0: list(range(31))})
    assert case.readers == [31 * x // 27 for x in range(27)]
    assert tuple(map(len, case.ciphertext)) == tuple(map(len, case.crib)) == LENGTHS
    for line, known in zip(case.crib, PREFIXES, strict=True):
        assert all(x is not None for x in line[:known])
        assert all(x is None for x in line[known:])


def validate(label, branch=None):
    case, root, truth = get_case(label)
    frame(label, case)
    assert len(replay(case.packet(), truth)) == 1027
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, read(PLAN)["arm"])
        if branch:
            with model.formula.section("initial_deck_branch"):
                model.formula.add(model.names.forward[branch["slot"]][branch["glyph"]])
        solver.set_phases(model.formula.phases)
        try:
            given = assumptions(model, truth, False)
        except AssertionError:
            if not branch:
                raise
            return dict(status="UNSAT", branch=branch["id"], exact_messages=9,
                        planted_literal_outside_domain=True)
        sat = solver.solve(assumptions=given)
        if sat:
            key, _ = decode(model, set(solver.get_model()))
            assert key == {field: truth[field] for field in key}
        answer = dict(status="SAT" if sat else "UNSAT", exact_messages=9,
                      branch=branch["id"] if branch else None, clauses=model.formula.counts())
        if label == "en0" and branch is None:
            _, _, donor = get_case("en1")
            bad, letter, attempt = find_wrong(case, truth, donor)
            prefix = [line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)]
            cipher = [line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)]
            assert decrypt(cipher, bad["q"], bad["T"], case.readers, prefix) == prefix
            move_literals = [model.moves[letter].inverse[new].get((old + 1) % case.n, FALSE)
                             for new, old in enumerate(bad["T"][letter])]
            unchanged = [model.names.forward[i][g] for i, g in enumerate(truth["q"])]
            unchanged.extend(model.moves[x].inverse[new][(old + 1) % case.n]
                             for x, row in enumerate(truth["T"]) if x != letter
                             for new, old in enumerate(row))
            assert not solver.solve(assumptions=list(set(unchanged + move_literals) - {TRUE}))
            answer["wrong_row"] = dict(status="UNSAT", changed_letter=letter, attempt=attempt,
                                       known_reads=sum(PREFIXES), missing_domain_literal=FALSE in move_literals)
    return answer


def stage0():
    started = read(Path("results/ljgrade31_1522_20261120/START.json"))["awake_origin"]
    assert awake() < started + 1800
    pins = c1_pins()
    frame("null", get_case("null")[0])
    results = {}
    for label in LABELS[:-1]:
        name = "check_" + label
        target = WORK / "runs" / f"{name}.json"
        timing = run_child(name, [*python(), __file__, "child", label, target], 240, started + 1800)
        assert timing["rc"] == 0, (name, timing)
        result = read(target)
        assert result["status"] == "SAT", (name, result)
        results[label] = dict(result, timing=timing)
    assert results["en0"]["wrong_row"]["status"] == "UNSAT"
    checkpoint("STAGE0", status="PASS", checks=results, score_pins=pins, known_letters=sum(PREFIXES),
               known_prefixes=PREFIXES, declared_known_fraction="7/16", cards=31, readers="supplied floor")


if __name__ == "__main__":
    setup()
    action, *args = sys.argv[1:]
    if action == "child":
        label, target, *branch = args
        task = next(x for x in read(PLAN)["tasks"] if x["id"] == branch[0]) if branch else None
        write(target, validate(label, task))
    else:
        assert action == "stage0"
        stage0()
