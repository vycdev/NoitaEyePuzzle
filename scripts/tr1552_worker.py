"""Check or solve the 1521 practice formula with the 1544 copy constraints."""
from dataclasses import replace
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from ct1544_worker import ARM, ClauseDigest, add_equalities, matches
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from kn25_1493_checks import assumptions, check_key, extract
from lf1458_family import family
from ro25b_checks import find_wrong
from ro25b_refute import prefix_case
import ro25b_eager as eager
from sc1409_replay_io import read, write
from sc1409_replay_sat import FALSE, awake
from sc1409_sat import SEED


def with_ties(base, groups):
    def build(solver, case, root, arm):
        model = base(solver, case, root, arm)
        # The frozen 1521 engine has already rejected this layout if an
        # emission has no reader. There is no complete letter map to tie.
        if not hasattr(model, "empty_emission"):
            add_equalities(model, groups)
        return model

    return build


def exhaust(case, groups):
    found = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = with_ties(eager.build, groups)(solver, case, toy_root(case), ARM)
        if hasattr(model, "empty_emission"):
            return found
        while solver.solve():
            key, pushes = extract(model, solver, "eager")
            sig = signature(key["q"], key["T"])
            assert sig not in found
            found[sig] = tuple(map(tuple, key["plaintext"]))
            model.block(key, pushes)
    return found


def toys(seed):
    rng = Random(seed)
    layouts = [row for row in family(7, 3) if row["row_zero_legal"]]
    assert len(layouts) >= 4
    rows = []
    for layout in layouts:
        readers = list(layout["readers"])
        q = rng.sample(range(7), 7)
        moves = [list(rng.choice(bank)) for bank in banks(7, tuple(readers))]
        text = [[1, 0], [1, 1, 0]]
        names = {i: q[i] for i in rng.sample(range(7), 4)}
        crib = [[1, None], [1, None, None]]
        case = LayoutCase(7, 3, names, {0: list(range(7)), 2: moves[2]},
                          encrypt(text, q, moves, readers), crib, "-", "-", readers)
        for guess in layouts:
            tested = replace(case, sites=list(guess["readers"]))
            # A supplied extra move reduces the finite search. Only use it
            # where legal under the guessed layout, as required by the input
            # contract. Production packets supply the identity row alone.
            if not all(legal_row(row, letter, tested.readers, 7) for letter, row in tested.moves.items()):
                continue
            expected = brute(tested)
            if guess == layout:
                assert signature(q, moves) in expected
            assert exhaust(tested, []) == expected, (layout["id"], guess["id"], "untied")
            groups = [[[0, 1], [1, 2]]]
            cross = [[[0, 1], [1, 1]]]
            for mode, ties in (("equal", groups), ("cross", cross)):
                subset = {sig: clear for sig, clear in expected.items() if matches(clear, ties)}
                assert exhaust(tested, ties) == subset, (layout["id"], guess["id"], mode)
                rows.append(dict(planted=layout["id"], tested=guess["id"], mode=mode,
                                 untied_keys=len(expected), tied_keys=len(subset),
                                 untied_texts=len(set(expected.values())), tied_texts=len(set(subset.values()))))
    assert any(row["untied_texts"] > row["tied_texts"] > 0 for row in rows)
    assert any(row["untied_keys"] and not row["tied_keys"] for row in rows)
    return dict(layouts=[row["id"] for row in layouts], cases=rows)


def supplied(packet, root, answer, ties):
    case, domain, key, groups = load_case(packet), read(root), read(answer), read(ties)["nonsingleton_classes"]
    assert matches(key["plaintext"], groups)
    assert len(replay(case.packet(), key)) == 1027
    assert SEED == 1409
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = with_ties(eager.build, groups)(solver, case, domain, ARM)
        check_key(model, solver, key, "eager")
        return dict(status="SAT", messages=9, characters=1027, counts=model.formula.counts(),
                    tie_clauses=model.formula.family_counts()["copy_ties"])


def digest(packet, root):
    case, domain = load_case(packet), read(root)
    records = []
    for build in (eager.build, with_ties(eager.build, [])):
        sink = ClauseDigest()
        model = build(sink, case, domain, ARM)
        records.append(dict(sha256=sink.digest(), counts=model.formula.counts()))
        del model
    frozen, empty = records
    assert frozen == empty
    return dict(frozen_1521=frozen, empty_ties=empty, stream="native signed 32-bit literals and zero delimiters")


def wrong(packet, answer, ties):
    case, key, groups = load_case(packet), read(answer), read(ties)["nonsingleton_classes"]
    letter, moves, attempt = find_wrong(case, key)
    assert legal_row(moves[letter], letter, case.readers, case.n)
    prefix = prefix_case(case)
    assert decrypt(prefix.ciphertext, key["q"], moves, case.readers, prefix.crib) == prefix.crib
    partial = replace(case, names=dict(enumerate(key["q"])),
                      moves={i: row for i, row in enumerate(key["T"]) if i != letter})
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = with_ties(eager.build, groups)(solver, partial, toy_root(partial), ARM)
        check_key(model, solver, key, "eager")
        given = assumptions(model, dict(q=key["q"], T=moves))
        assert FALSE not in given and not solver.solve(assumptions=given)
    return dict(status="UNSAT", replaced_letter=letter, alternative_row=moves[letter], attempt=attempt,
                legal_row=True, known_reads_preserved=sum(map(len, prefix.crib)), all_assumptions_encoded=True)


def main():
    started = awake()
    action, output, *argv = sys.argv[1:]
    if action == "solve":
        packet, root, ties, stop, launched, limit = argv
        groups = read(ties)["nonsingleton_classes"] if ties != "-" else []
        with patch.object(eager, "build", with_ties(eager.build, groups)):
            eager.solve(load_case(packet), read(root), Path(output), float(stop), int(limit),
                        started, float(launched), ARM)
        return
    if action == "toys":
        result = toys(int(argv[0]))
    else:
        result = {"supplied": supplied, "digest": digest, "wrong": wrong}[action](*argv)
    write(output, result)


if __name__ == "__main__":
    main()
