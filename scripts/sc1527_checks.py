"""Run separate E+P supplied-key and archive certificate checks."""
import sys

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from ds1484_packets import decrypt, encrypt, legal_row, replay
from es1487_checks import assumptions, find_wrong
import es1487_engine as engine
from lb1394_common import PREFIXES, awake
from sc1409_replay_io import read, text_hash, write
from sc1409_sat import FALSE, SEED, TRUE


def check(case_path, root_path, answer_path, donor_path):
    case, root, truth = load_case(case_path), read(root_path), read(answer_path)
    bad, letter, attempt = find_wrong(case, truth, read(donor_path))
    packet = case.packet()
    prefix = [line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)]
    cipher = [line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)]
    assert len(replay(packet, truth)) == 1027
    assert legal_row(bad["T"][letter], letter, case.readers, case.n)
    assert decrypt(cipher, bad["q"], bad["T"], case.readers, prefix) == prefix
    assert decrypt(case.ciphertext, bad["q"], bad["T"], case.readers, case.crib) is None
    assert encrypt(truth["plaintext"], bad["q"], bad["T"], case.readers) != case.ciphertext
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = engine.build(solver, case, root, "E+P")
        solver.set_phases(model.formula.phases)
        assert solver.solve(assumptions=assumptions(model, truth, False))
        decoded, _ = engine.decode(model, set(solver.get_model()))
        assert decoded == {field: truth[field] for field in decoded}
        wrong = [model.names.forward[i][glyph] for i, glyph in enumerate(bad["q"])]
        wrong.extend(move.inverse[new].get((old + 1) % case.n, FALSE)
                     for move, row in zip(model.moves, bad["T"], strict=True)
                     for new, old in enumerate(row))
        assert not solver.solve(assumptions=list(dict.fromkeys(lit for lit in wrong if lit != TRUE)))
    return dict(status="PASS", cards=case.n, exact_messages=9, text_sha256=text_hash(decoded["plaintext"]),
                changed_letter=letter, row_draw=attempt, prefix_reads=sum(PREFIXES),
                wrong_row_full_replay="REJECTED", wrong_row_formula="UNSAT")


def branch(solver, case, root, arm, slot, glyph, build):
    model = build(solver, case, root, arm)
    with model.formula.section("initial_deck_branch"):
        model.formula.add(model.names.forward[int(slot)][int(glyph)])
    return model


def archive(case_path, root_path, output, deadline, invoked, slot, glyph):
    original = engine.build
    engine.build = lambda solver, case, root, arm: branch(solver, case, root, arm, slot, glyph, original)
    start = awake()
    engine.solve(load_case(case_path), read(root_path), output, float(deadline), 1, start, float(invoked), "E+P")


def replay_archive(case_path, root_path, archive_path, slot, glyph):
    case, root = load_case(case_path), read(root_path)
    record = read(archive_path)["certificates"][0]
    witness = record["witness"]
    assert len(replay(case.packet(), witness)) == 1027
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = branch(solver, case, root, "E+P", slot, glyph, engine.build)
        solver.set_phases(model.formula.phases)
        assert solver.solve(assumptions=assumptions(model, witness, False))
        decoded, _ = engine.decode(model, set(solver.get_model()))
        assert decoded == witness
    digest = text_hash(decoded["plaintext"])
    assert digest == record["text_sha256"]
    return dict(status="PASS", text_sha256=digest, exact_messages=9, hashes_match=True,
                supplied_key=True, supplied_plaintext=False)


if __name__ == "__main__":
    from pathlib import Path

    command, *args = sys.argv[1:]
    if command == "check":
        target, *rest = args
        write(target, check(*rest))
    elif command == "archive-witness":
        target, *rest = args
        write(target, replay_archive(*rest))
    else:
        assert command == "archive"
        packet, root, target, *rest = args
        archive(packet, root, Path(target), *rest)
