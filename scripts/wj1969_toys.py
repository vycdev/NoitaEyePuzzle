"""Enumerate all finite keys independently of the SAT window clauses."""
from collections import Counter
from itertools import permutations
from random import Random

from ft1578_runtime import write
from jc1962_cases import absent_letters, replay, replay_class
from jc1962_toys import moves, toy_encode
from jl1966_cases import at_zero, hide
from wj1969_model import build, chart, next_key, overlap_conflicts
from wj1969_windows import agrees, equalities


def exhaustive(case, windows):
    n, count = case["n"], case["reader_count"]
    absent = sorted(absent_letters(case))
    for ordinary in permutations(range(1, n), count - 1):
        if [ordinary[a] for a in absent] != sorted(ordinary[a] for a in absent):
            continue
        sites = (*ordinary, 0)
        reads = {p: a for a, p in enumerate(sites)}
        for q in permutations(range(n)):
            for move in moves(n, case["width"]):
                plain = []
                for glyphs, prefix in zip(case["ciphertext"], case["prefixes"], strict=True):
                    board = q
                    line = []
                    for t, glyph in enumerate(glyphs):
                        letter = reads.get(board.index(glyph))
                        if letter is None or (t < len(prefix) and letter != prefix[t]):
                            break
                        line.append(letter)
                        advanced = board[1:] + board[:1]
                        board = tuple(advanced[p] for p in move) if letter == count - 1 else advanced
                    else:
                        plain.append(line)
                        continue
                    break
                else:
                    if agrees(plain, equalities(windows)):
                        yield dict(q=list(q), sites=list(sites), separator_row=move, plaintext=plain)


def validate(path):
    results = []
    for trial in range(12):
        rng = Random(19692000 + trial)
        n = 4 + trial % 2
        count = 3
        q = rng.sample(range(n), n)
        sites = rng.sample(range(1, n), count - 1) + [0]
        move = list(range(n))
        a, b = rng.sample(range(n), 2)
        move[a], move[b] = b, a
        text = [rng.choices(range(count), k=13) for _ in range(3)]
        text[1][2:7] = text[0][3:8]
        text[2][4] = (text[0][3] + 1) % count
        cipher = toy_encode(sites, q, move, text)
        true = [(0, 3, 1, 2, 5), (0, 5, 1, 4, 3)]
        wrong = [(0, 3, 2, 4, 1)]
        checks = [(text, ()), (text, true), (text, true + wrong),
                  ([[line[0]] for line in text], ())]
        # Windows-only toys keep the copy and exercise the unknown reader domains.
        empty = [[] for _ in text]
        checks += [(empty, true)]
        # Two valid charts can have an incompatible union. Find the shortest
        # such literal span, so its prefix and final singleton are compatible.
        conflict = next(((s, t, width) for width in range(2, 6)
                         for s in range(14 - width) for t in range(14 - width)
                         if chart(cipher, (0, s, 1, t, width)) is None), None)
        if conflict:
            s, t, width = conflict
            touching = [(0, s, 1, t, width - 1), (0, s + width - 1, 1, t + width - 1, 1)]
            assert all(chart(cipher, w) is not None for w in touching)
            assert list(overlap_conflicts(cipher, touching)) == [(0, 1)]
            checks += [(empty, touching), (empty, [(0, s, 1, t, width)])]
        for index, (prefixes, windows) in enumerate(checks):
            toy_cipher = cipher if index != 3 else [line[:1] for line in cipher]
            case = at_zero(hide(dict(n=n, width=2, reader_count=count, ciphertext=toy_cipher,
                                     prefixes=prefixes)))
            expected = list(exhaustive(case, windows))
            model = build(case, windows, mode="second")
            try:
                found = next_key(model)
                assert bool(found) == bool(expected), (trial, index)
                second = None
                if found:
                    assert found in expected and agrees(found["plaintext"], equalities(windows))
                    replay(case, found)
                    model.block_joint_key(found["q"], found["separator_row"], found["sites"])
                    second = next_key(model)
                    assert bool(second) == (len(expected) > 1), (trial, index)
                    if second:
                        assert second in expected and second != found
                        replay(case, second)
            finally:
                model.solver.delete()
            classes = {replay_class(w["plaintext"], absent_letters(case)) for w in expected}
            if found:
                model = build(case, windows, mode="second")
                try:
                    model.block_replay(found["plaintext"])
                    alternative = next_key(model)
                    assert bool(alternative) == (len(classes) > 1), (trial, index, "class block")
                    if alternative:
                        assert alternative in expected
                        assert replay_class(alternative["plaintext"], absent_letters(case)) !=                                replay_class(found["plaintext"], absent_letters(case))
                finally:
                    model.solver.delete()
            results.append(dict(trial=trial, check=index, cards=n, windows=windows,
                                key_count=len(expected), class_count=len(classes)))
    tally = Counter("keyless" if r["key_count"] == 0 else "unique" if r["key_count"] == 1
                    else "ambiguous" for r in results)
    assert min(tally.values()) >= 8 and len(tally) == 3
    assert sum(r["check"] == 5 and r["key_count"] == 0 for r in results) >= 8
    write(path, dict(status="PASS", tally=dict(tally), checks=results))
