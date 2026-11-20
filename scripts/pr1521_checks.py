"""Independent finite and supplied-key checks of the pinned puzzle adapter."""
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

import pr1521_run as run
from hy1497_brute import banks, brute, signature
from hy1497_checks import assumptions
from hy1497_formula import FALSE, TRUE
from hy1497_packets import decrypt, encrypt, legal_row, replay
from hy1497_sat import SEED
from hy1497_toyroot import toy_root
from pin1503_engine import build, constrain, enumerate_texts
from ro25b_checks import find_wrong
from ro25b_refute import prefix_case
from sc1409_replay_io import Case
from lf1458_family import family


def toy_checks(output, invoked):
    rng = Random(152107)
    layouts = [row for row in family(7, 3) if row["row_zero_legal"]]
    assert len(layouts) >= 2
    rows = []
    for trial, layout in enumerate(layouts):
        readers = list(layout["readers"])
        q = rng.sample(range(7), 7)
        moves = [list(rng.choice(bank)) for bank in banks(7, tuple(readers))]
        short = trial % 2 == 0
        planted = [[1, 2] for _ in range(8)] + [[1, 1]] if short else [
            [rng.randrange(3) for _ in range(7 + i % 4)] for i in range(9)]
        crib = [[line[0]] + [None] * (len(line) - 1) for line in planted]
        cipher = encrypt(planted, q, moves, readers)
        if short:
            # Leave the two post-move read sites unnamed so that multiple texts
            # can agree with the same withheld packet.
            hidden = {(moves[1][readers[letter]] + 1) % 7 for letter in (0, 2)}
            names = {i: q[i] for i in range(7) if i not in hidden}
        else:
            names = {i: q[i] for i in rng.sample(range(7), 4)}
        packet = Case(7, 3, names, {0: list(range(7)), 1: moves[1]}, cipher, crib, "toy", "toy")
        assert "sites" not in vars(packet)
        pins = [[m, i, letter] for m, line in enumerate(planted) for i, letter in enumerate(line) if i]
        impossible = [[8, len(planted[8]) - 1, (planted[8][-1] + 1) % 3]]
        for guess in layouts:
            case = run.ro25_inputs.clamped(packet, dict(guess, readers=list(guess["readers"])))
            domain = toy_root(case)
            original = brute(case)
            if guess == layout:
                assert signature(q, moves) in original
                impossible = [next((m, i, letter) for m, i, _ in pins for letter in range(3)
                                   if all(text[m][i] != letter for text in original.values()))]
            for mode, anchors in (("sparse", pins[-1:] if short else pins[::5]), ("all", pins), ("impossible", impossible)):
                pinned = constrain(case, anchors)
                # Use allowed key rows even when a fixed supplied row from the
                # other layout is illegal under the guessed readers.
                legal = all(legal_row(row, letter, case.readers, case.n)
                            for letter, row in case.moves.items())
                expected = set(brute(pinned).values()) if legal else set()
                dest = output.with_name(f"{trial}_{guess['id']}_{mode}.json")
                enumerate_texts(case, domain, anchors, dest, 180, run.TEXTS, invoked)
                raw = run.read(dest)
                found = set()
                for row in raw["certificates"]:
                    witness = row["witness"]
                    replay(pinned.packet(), witness)
                    found.add(tuple(map(tuple, witness["plaintext"])))
                assert found == expected and len(found) == len(raw["certificates"]), (trial, guess["id"], mode)
                assert raw["status"] in ({"EXHAUSTED"} if found else {"UNSAT", "UNSAT_ROOT"})
                rows.append(dict(trial=trial, planted_layout=layout["id"], tested_layout=guess["id"],
                                 pins=len(anchors), mode=mode, texts=len(found), status=raw["status"]))
    assert any(row["texts"] > 1 for row in rows)
    run.write(output, rows)


def supplied_checks(output, control):
    entry = run.read(control)
    case = run.load_case(run.checked(entry["packet"]))
    root = run.read(run.checked(entry["root"]))
    truth = run.read(run.checked(entry["answer"]))
    assert case.n == 29 and len(case.ciphertext) == 9
    clear = replay(case.packet(), truth)
    assert len(clear) == 1027 and run.c1.verify_key(case, truth) == clear
    pins = [[m, i, x] for m, line in enumerate(truth["plaintext"])
            for i, x in enumerate(line) if case.crib[m][i] is None]
    assert len(pins) == 617
    letter, wrong, attempt = find_wrong(case, truth)
    prefix = prefix_case(case)
    assert sum(map(len, prefix.crib)) == 410
    assert legal_row(wrong[letter], letter, case.readers, case.n)
    assert decrypt(prefix.ciphertext, truth["q"], wrong, case.readers, prefix.crib) == prefix.crib
    pinned = constrain(case, pins)
    assert decrypt(case.ciphertext, truth["q"], wrong, case.readers, pinned.crib) is None

    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, pins)
        assert solver.solve(assumptions=assumptions(model, truth, True))
        key, pushes = model.candidate(set(solver.get_model()))
        assert key == {field: truth[field] for field in key}
        decoded, failures = model.trace(key, pushes, set(solver.get_model()))
        assert not failures and decoded == truth["plaintext"]
        original = {lit for site, glyph in enumerate(truth["q"])
                    if (lit := model.names.forward[site][glyph]) != TRUE}
        original.update(move.inverse[new].get((old + 1) % case.n, FALSE)
                        for move, row in zip(model.moves, wrong, strict=True)
                        for new, old in enumerate(row))
        reduction = FALSE in original
        assert not solver.solve(assumptions=sorted(original - {TRUE}))
    run.write(output, dict(status="PASS", exact_messages=9, known_reads_preserved=410,
                           true_pins=617, supplied_key="SAT", wrong_legal_row="UNSAT",
                           layout=entry["layout"], changed_letter=letter, wrong_row_attempt=attempt,
                           wrong_literal_outside_domain=reduction))


def archive_replay(entries, seals, answers):
    old = run.read(run.PRIOR / "FRESH_GRADE.json")["cases"]
    rows = {}
    for label in run.CASES:
        entry, seal, expected = entries[label], seals[label], old[label]
        assert list(entry) == expected["survivors"]
        union, by_layout = run.baseline.pooled(entry, seal["engines"])
        reference = replay(answers[label]["packet"], answers[label]["key"]) if label in answers else None
        scores = {}
        for layout, (pool, stats) in by_layout.items():
            scores[layout] = {}
            for arm, job in stats.items():
                best = run.best((row for row in pool.entries if arm in row["engines"]), reference) if reference else None
                record = expected["layouts"][layout][arm]
                assert best == record["best_correct"] and job["certificates"] == record["certificates"]
                scores[layout][arm] = dict(best=best, texts=job["certificates"], evaluable=job["evaluable"])
        pick, rule = run.c1.choose_c1(union, run.c1.ranked(union))
        assert (None if pick is None else pick["text_sha256"]) == (
            expected["C1"]["text_sha256"] if expected["C1"] else None)
        assert len(union.entries) == expected["distinct"] and rule == expected["C1_rule"]
        rows[label] = dict(survivors=list(entry), pool_scores=scores, distinct=len(union.entries),
                           pick=expected["C1"]["correct"] if expected["C1"] else None, c1_rule=rule)
    return rows


def correctness():
    from pr1521_run import WORK, PYTHON, ROOT, Job, runtime, pin

    deadline = run.stage("STAGE0", 1800)
    dependencies = run.frozen_dependencies()
    packets, entries, seals = run.archived_inputs()
    answers = run.archived_answers()
    control = WORK / "inputs/control.json"
    key = WORK / "inputs/control_key.json"
    layout = answers["en1"]["layout"]
    run.write(key, answers["en1"]["key"])
    run.write(control, dict(entries["en1"][layout], answer=pin(key), layout=layout))
    here = ROOT / "scripts/pr1521_checks.py"
    folder = WORK / "stage0"
    folder.mkdir(exist_ok=True)
    toy = folder / "toy.json"
    supplied = folder / "supplied.json"
    timings = runtime.pair_jobs(
        Job(folder / "toys", 180, lambda began: [PYTHON, "-B", here, "toys", toy, began], deadline),
        Job(folder / "supplied", 180, lambda _: [PYTHON, "-B", here, "supplied", supplied, control], deadline))
    assert all(t["reaped"] and not t["watchdog"] and not t["returncode"] for t in timings)
    census, _ = run.roots(packets, folder, export=False, deadline=deadline)
    prior = run.read(run.PRIOR / "FRESH_CENSUS.json")["cases"]
    for label, record in census.items():
        assert record["survivors"] == prior[label]["survivors"]
    scored = archive_replay(entries, seals, answers)
    runtime.checkpoint("STAGE0", status="PASS", toy_cases=run.read(toy),
                       supplied_key=run.read(supplied), timing=timings, census=census,
                       archived_scores=scored, frozen_dependencies=dependencies)


if __name__ == "__main__":
    action, output, arg = sys.argv[1:]
    if action == "toys":
        toy_checks(Path(output), float(arg))
    else:
        assert action == "supplied"
        supplied_checks(Path(output), Path(arg))
