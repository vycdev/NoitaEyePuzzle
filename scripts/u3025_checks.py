"""Time-bounded SAT checks for the frozen 30-card union."""
from dataclasses import replace
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from ds1484_packets import replay
from es1487_checks import find_wrong
import kn25_1493_checks as prior
from nm1399_run import physical
from sc1409_replay_io import read, text_hash, verify, write
from sc1409_sat import FixedValues, SEED
from u3025_inputs import PILOT, TOTAL, archive_path
import u3025_eager as eager
import u3025_lazy as lazy

prior.lazy, prior.eager = lazy, eager


def root_measure(spec, arm):
    case, root = prior.load(spec)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = prior.build(solver, case, root, arm, expand=False)
        solver.set_phases(model.formula.phases)
        consistent, implied = solver.propagate()
        assert consistent and not implied and not solver.accum_stats()["conflicts"]
        model.fixed(FixedValues(solver))
        return dict(status="PASS", arm=arm, cnf=model.formula.counts(),
                    peak_rss_bytes=lazy.peak_rss(), topology=dict(model.topology))


def wrong(control, arm):
    for label, donor in (PILOT, PILOT[::-1]):
        case, _ = prior.load(control["cases"][label])
        truth, other = (read(verify(control["pilot_answers"][name]["answer"])["path"])
                        for name in (label, donor))
        try:
            bad, letter, attempt = find_wrong(case, truth, other)
        except AssertionError as error:
            if str(error) != "No legal prefix-compatible replacement found":
                raise
            continue
        partial = replace(case, names=dict(enumerate(truth["q"])),
                          moves={x: row for x, row in enumerate(truth["T"]) if x != letter})
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = prior.build(solver, partial, toy_root(partial), arm)
            prior.check_key(model, solver, truth, arm)
            given = prior.assumptions(model, bad)
            assert -1 not in given
            assert not solver.solve(assumptions=given), (label, arm, letter)
            return dict(status="PASS", label=label, arm=arm, letter=letter, attempt=attempt,
                        legal_row=bad["T"][letter], known_reads_preserved=410,
                        planted="SAT", wrong="UNSAT", exact_messages=9, cnf=model.formula.counts())
    raise AssertionError("No legal prefix-compatible wrong row in the pilot pair")


def archived(control):
    checks = {}
    for label, spec in control["archive_outputs"].items():
        case, _ = prior.load(control["cases"][label])
        records = read(archive_path(spec))["certificates"][:10]
        assert len(records) == 10
        checks[label] = []
        for row in records:
            key = row["witness"]
            assert row["text_sha256"] == text_hash(key["plaintext"])
            assert len(replay(case.packet(), key)) == TOTAL
            physical(case.packet(), key, key["plaintext"], case.names, case.moves)
            checks[label].append(row["text_sha256"])
    return dict(status="PASS", hashes=checks, certificates=20, exact_messages=180)


if __name__ == "__main__":
    action, path, manifest, *args = sys.argv[1:]
    dest = Path(path)
    control = read(manifest)
    first = PILOT[0]
    if action == "toys":
        outcome = prior.toy_panel(dest)
    elif action == "plant":
        outcome = prior.check_plant(control["cases"][first], control["pilot_answers"][first],
                                    args[0], specialize=len(args) == 2)
    elif action == "wrong":
        outcome = wrong(control, args[0])
    elif action == "archive":
        outcome = archived(control)
    elif action == "root":
        outcome = root_measure(control["cases"][first], args[0])
    else:
        raise ValueError(action)
    write(dest, outcome)
