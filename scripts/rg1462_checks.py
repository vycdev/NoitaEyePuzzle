"""Compare the selected repair model with the historical finite controls."""
import hashlib
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

from bt1440_checks import toy_case
from cf1453_data import verified
from er1459_checks import SEED, TOYS
from er1459_model import cp_solver, make_fill
from lr1434_score import Model
from rg1462_common import PRIOR, output
from rg1462_guide import branching_strategy, guide
from rg1462_search import HINT, RESCORE
from sc1409_replay_io import parse, read, write
from te1444_checks import check_optimum, compact_projection
from te1444_pins import exterior, score_tail
from to1442_model import ROOT_SECONDS, Root, weights


def exact_toys(mode, deadline):
    settings = read(PRIOR / "FREEZE.json")
    reference = parse(verified(settings["inputs"]["dev_EN_a"]["packet"]))
    rooter = Root(verified(settings["root"]))
    rng = Random(SEED)
    receipts = []
    for trial in range(TOYS):
        case, planted, brute, _ = toy_case(reference, rng, trial)
        message = rng.randrange(len(case.crib))
        line = planted["plaintext"][message]
        start = rng.randrange(1, len(line)) if len(case.crib) > 1 else 1
        scores = weights(case, "SHUFFLED" if trial % 6 == 0 else "TAILOPT")
        outside = exterior(planted["plaintext"], message, start)
        legal = {text[message][start:]: key for text, key in brute.items()
                 if exterior(text, message, start) == [tuple(x) for x in outside]}
        expected = max(score_tail(scores, [*line[:start], *tail], start) for tail in legal)
        fill, _ = make_fill(rooter, case, planted, message, start, scores,
                            output(f"toy_{trial:03}").with_suffix(""), ROOT_SECONDS)
        assert fill is not None
        branches = 0
        if mode == HINT:
            seed, prefix, info = guide(fill, case, Model(case), outside, planted, deadline)
            assert tuple(seed["plaintext"][message][start:]) in legal
            assert any(tail[:len(prefix)] == prefix for tail in legal)
            branches = branching_strategy(fill, prefix)
        compact_projection(fill, case, legal)
        check_optimum(fill, cp_solver, case, message, start, scores, set(legal), expected)
        if mode == RESCORE:
            for tail in legal:
                fill.block(tail)
            assert cp_solver(15).solve(fill.model) == cp_model.INFEASIBLE
        receipts.append(dict(trial=trial, legal=len(legal), optimum=expected, guide_branches=branches))
    old = read(PRIOR / "STAGE1.json")["toys"]["cases"]
    assert [(r["legal"], r["optimum"]) for r in receipts] == [(r["fillings"], r["optimum"]) for r in old]
    write(output("fixed_toys"), dict(status="PASS", mode=mode, seed=SEED, trials=receipts,
                                     distinct_fillings_summed=sum(r["legal"] for r in receipts)))


def deterministic_bytes(document):
    measure = {"seconds", "root_seconds", "built_seconds", "solver_seconds",
               "first_legal_seconds", "first_changed_seconds"}

    def clean(value):
        if isinstance(value, dict):
            return {key: clean(item) for key, item in value.items() if key not in measure}
        if isinstance(value, list):
            return [clean(item) for item in value]
        return value

    return (json.dumps(clean(document), indent=2) + "\n").encode()


def verify_off(label, path):
    frozen = read(PRIOR / "STAGE3.json")["runs"][label]["attempts"][0]
    old = verified(frozen["output"])
    fresh = read(path)
    expected = deterministic_bytes(read(old))
    actual = deterministic_bytes(fresh)
    assert actual == expected, (label, {k: (read(old).get(k), v) for k, v in fresh.items()
                                      if k != "candidates" and v != read(old).get(k)})
    write(output(f"off_check_{label}"), dict(status="PASS", label=label,
        deterministic_bytes=len(expected), deterministic_sha256=hashlib.sha256(expected).hexdigest(),
        raw_bytes_equal=old.read_bytes() == Path(path).read_bytes(),
        clock_fields_removed=["seconds", "root_seconds", "built_seconds", "solver_seconds",
                              "first_legal_seconds", "first_changed_seconds"]))
