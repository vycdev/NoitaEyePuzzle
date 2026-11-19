"""Independent finite checks and same-text membership tests for the clause variant."""
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula
from cl1466_engine import LayoutCase
from cl1466_watch import WORK
from cs1464_checks import banks, brute_force, frozen_key
from cs1464_inputs import RUNGS, positions
from nm1399_run import encrypt, physical
from sc1409_replay_io import text_hash, read, write
from sc1409_replay_sat import awake
from sc1409_sat import SEED


def toy_root(case):
    """A superset of root domains, computed without invoking the clause solver."""
    n = case.n
    glyphs = (1 << n) - 1
    names = [1 << case.names[i] if i in case.names else
             glyphs & ~sum(1 << g for g in case.names.values()) for i in range(n)]
    rows = [
        [1 << ((case.moves[x][new] + 1) % n) if x in case.moves else
         glyphs & ~(1 << case.readers[x]) if new in case.readers else glyphs
         for new in range(n)] for x in range(case.a)
    ]
    states = {()}
    for crib in case.crib:
        length = next((i for i, x in enumerate(crib) if x is None), len(crib))
        states.update(tuple(crib[:i]) for i in range(1, length))
    return dict(status="ROOT_COMPLETE", root_domains=[
        g for row in [*rows, names, *([glyphs] * n for _ in range(len(states) - 1))] for g in row
    ])


def exhaust(case, root):
    from cl1466_lean import lean_layout

    encoding, args, options, _, _ = lean_layout("adaptive", case, root)
    observed = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        model = encoding(MeteredFormula(solver), case, root, *args)
        model.prepare("A")
        while solver.solve():
            values = set(solver.get_model())
            key, pushes = model.candidate(values)
            text, failures = model.trace(key, pushes, values)
            assert not failures
            physical(case.packet(), key, text, case.names, case.moves)
            signature = frozen_key(key["q"], key["T"])
            assert signature not in observed
            observed[signature] = tuple(map(tuple, text))
            model.block(key, pushes)
    return observed


def key_fits(case, root, key, expect=True, force_compaction=False):
    from cl1466_lean import compact_layout, lean_layout

    layout = compact_layout if force_compaction else lean_layout
    encoding, args, options, _, _ = layout("adaptive", case, root)
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        model = encoding(MeteredFormula(solver), case, root, *args)
        model.prepare("A")
        for slot, glyph in enumerate(key["q"]):
            solver.add_clause([model.names.forward[slot][glyph]])
        for move, row in zip(model.moves, key["T"], strict=True):
            for new, old in enumerate(row):
                solver.add_clause([move.inverse[new][(old + 1) % case.n]])
        assert solver.solve() == expect
        if expect:
            values = set(solver.get_model())
            found, pushes = model.candidate(values)
            text, failures = model.trace(found, pushes, values)
            assert not failures and text == key["plaintext"]


def toys(output, seed, count):
    from cl1466_lean import lean_layout
    import cs1464_engine as engine

    rng = Random(seed)
    old_layout = engine.layout
    old_case = read("results/clauselean_1466_20261119/PINS.json")["inputs"]["replay"][0]["path"]
    from sc1409_replay_io import parse
    reference = parse(old_case)
    checks, wrong = [], None
    for trial in range(count):
        n, a = 7, 2 if trial % 3 else 3
        slots = list(range(n))
        readers = [0, *rng.sample(range(1, n - 1), a - 1)]
        deck = rng.sample(slots, n)
        names = dict(zip(range(2 if a == 2 else 4), deck))
        moves = [rng.choice(rows) for rows in banks(tuple(readers))]
        case = LayoutCase(n, a, names, {0: slots}, [], [], reference.lm,
                          reference.source_model, readers)
        used = a - 1 if trial % 6 == 0 else a
        sizes = [rng.randint(20, 25) for _ in range(1 + trial % 2)]
        text = [[rng.randrange(used) for _ in range(size)] for size in sizes]
        masks = [positions(size, RUNGS["38"])["B"] for size in sizes]
        case.ciphertext = encrypt(case.packet(), deck, moves, text)
        case.crib = [[x if i in mask else None for i, x in enumerate(body)]
                     for body, mask in zip(text, masks, strict=True)]
        root = toy_root(case)
        expected = brute_force(case)
        assert frozen_key(deck, moves) in expected
        actual = exhaust(case, root)
        assert actual == expected, (trial, len(actual), len(expected))
        key = dict(q=deck, T=moves, plaintext=text)
        key_fits(case, root, key)
        dest = WORK / "outputs" / f"toy_{trial}.json"
        start = awake()
        try:
            engine.layout = lean_layout
            engine.solve(case, root, dest, start + 10, 0, start, start, "adaptive")
        finally:
            engine.layout = old_layout
        result = read(dest)
        assert result["status"] == "EXHAUSTED", (trial, result["status"])
        assert {row["text_sha256"] for row in result["certificates"]} == {
            text_hash(text) for text in actual.values()
        }
        checks.append(dict(trial=trial, readers=readers, keys=len(actual),
                           texts=len(result["certificates"]), planted_key_legal=True))

        if wrong is None:
            i = masks[0][-1]
            crib = [row.copy() for row in case.crib]
            assert any(x is None for x in crib[0][:i])
            crib[0][i] = (crib[0][i] + 1) % a
            bad = replace(case, crib=crib)
            key_fits(bad, toy_root(bad), key, expect=False)
            inconsistent = replace(case, ciphertext=[case.ciphertext[0]] * 2,
                                   crib=[case.crib[0], crib[0]])
            assert not exhaust(inconsistent, toy_root(inconsistent))
            wrong = dict(trial=trial, message=1, zero_based_position=i, status="UNSAT",
                         also_rejected_with_conflicting_duplicate_path=True)
    assert wrong and max(row["keys"] for row in checks) > 1
    write(output, dict(cases=checks, wrong_interior_known_letter_with_planted_key=wrong))


if __name__ == "__main__":
    if sys.argv[1] == "member":
        from cl1466_engine import load_case

        _, packet, root, answer, output = sys.argv[1:]
        case = load_case(packet)
        key_fits(case, read(root), read(answer), force_compaction=True)
        write(output, dict(status="SAT", exact_messages=len(case.crib), compact=True))
    else:
        output, seed, count = sys.argv[1:]
        toys(Path(output), int(seed), int(count))
