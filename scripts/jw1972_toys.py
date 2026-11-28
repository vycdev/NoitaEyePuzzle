"""Exhaustive checks for divided copy spans, retractions and replay classes."""
from random import Random
from time import process_time

from ft1578_runtime import read, write
from jc1962_cases import absent_letters, replay, replay_class
from jc1962_model import next_key
from jc1962_toys import toy_encode
from jl1966_cases import at_zero, hide, pattern, rotate
from jw1972_model import RetractingJoin, split_windows
from wj1969_model import chart
from wj1969_windows import agrees, equalities
import wj1969_toys as frozen_toys


def validate(path):
    frozen_build = frozen_toys.build

    def segmented(case, windows, mode):
        return RetractingJoin(case, windows, mode).model

    try:
        frozen_toys.build = segmented
        original = path.with_name("segmented_exhaustive.json")
        frozen_toys.validate(original)
    finally:
        frozen_toys.build = frozen_build

    cases = []
    for trial in range(12):
        rng = Random(19729900 + trial)
        n = 4 + trial % 2
        count = 3
        sites = [*rng.sample(range(1, n), count - 1), 0]
        q = rng.sample(range(n), n)
        a, b = rng.sample(range(n), 2)
        move = list(range(n))
        move[a], move[b] = b, a
        text = [rng.choices(range(count), k=16) for _ in range(3)]
        text[1][2:14] = text[0][1:13]
        text[1][11] = (text[1][11] + 1) % count
        cipher = toy_encode(sites, q, move, text)
        windows = [(0, 1, 1, 2, 12)]
        segments = split_windows(windows)
        assert [s.trust[:2] for s in segments] == [(0, 12), (4, 12), (0, 12)]
        clean = [s.span for s in segments if agrees(text, equalities([s.span]))]
        assert clean == [s.span for s in segments[:2]]
        case = at_zero(hide(dict(n=n, width=2, reader_count=count, ciphertext=cipher,
                                 prefixes=[line[:12] for line in text])))
        expected = list(frozen_toys.exhaustive(case, clean))
        assert expected and not list(frozen_toys.exhaustive(case, windows))
        classes = {replay_class(key["plaintext"], absent_letters(case)) for key in expected}
        puzzle = RetractingJoin(case, windows, mode="second")
        try:
            witness = puzzle.first_key()
            assert witness in expected and list(puzzle.active) == [0, 1]
            assert [row["dropped"] for row in puzzle.retractions] == [2]
            replay(case, witness)
            puzzle.model.block_replay(witness["plaintext"])
            second = next_key(puzzle.model)
            assert bool(second) == (len(classes) > 1)
            if second:
                assert second in expected and replay_class(second["plaintext"], absent_letters(case)) != (
                    replay_class(witness["plaintext"], absent_letters(case)))
            cases.append(dict(trial=trial, cards=n, expected_keys=len(expected),
                              replay_classes=len(classes), false_segment_has_chart=bool(chart(cipher, segments[2].span)),
                              retractions=puzzle.retractions))
        finally:
            puzzle.model.solver.delete()
    old = read(original)
    assert all(len(case["retractions"]) == 1 for case in cases)
    assert any(case["false_segment_has_chart"] for case in cases)
    write(path, dict(status="PASS", original_harness_checks=len(old["checks"]),
                     original_harness_tally=old["tally"], planted_false_segment_cases=cases))


def known_key(path, answer_path, cipher_path):
    started = process_time()
    answer = read(answer_path)
    inputs = read(cipher_path)
    cipher, windows = inputs["ciphertext"], inputs["windows"]
    count = len(answer["sites"])
    plain, names = pattern(answer["plaintext"], count - 1)
    key = rotate(answer, answer["sites"][-1])
    free_names = sorted(set(range(count)) - set(names.values()))
    unplaced = sorted(set(range(count)) - set(names), key=key["sites"].__getitem__)
    names.update(zip(unplaced, free_names, strict=True))
    sites = [None] * count
    for actual, token in names.items():
        sites[token] = key["sites"][actual]
    witness = dict(key, sites=sites, plaintext=plain)
    case = at_zero(dict(n=len(key["q"]), width=16, reader_count=count, ciphertext=cipher, pattern=plain))
    messages = replay(case, witness)
    puzzle = RetractingJoin(case, windows, mode="second")
    model = puzzle.model
    try:
        for pos, glyph in enumerate(key["q"]):
            model.f.add([model.reset_map[pos][glyph]])
        for dest, source in enumerate(key["separator_row"]):
            flag = model.moves[dest][source]
            if flag is not None:
                model.f.add([flag])
        for token, site in enumerate(sites):
            model.f.add([model.site[token][site]])
        found = puzzle.first_key()
        assert found == witness and not puzzle.retractions
        assert agrees(found["plaintext"], equalities(windows))
    finally:
        model.solver.delete()
    write(path, dict(status="PASS", reencrypted_messages=messages,
                     pasted_cell_pairs=len(set(equalities(windows))), reader_sites=count,
                     replayed_chars=sum(map(len, plain)), cpu_seconds=round(process_time()-started, 6)))
