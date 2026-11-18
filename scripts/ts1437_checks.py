"""Exhaustive seven-card controls and report-only full-size practice checks."""
from itertools import permutations
from pathlib import Path
from random import Random
import sys

from lr1434_score import Model
from lr1434_toys import compatible_keys
from nm1399_run import encrypt, legal_row, physical
from sc1409_replay_io import Case, parse, pin, read, write
from ts1437_pins import WORK
from ts1437_search import Search, hidden_start

SEED = 143701


def alternatives(path):
    with Path(path).open() as stream:
        return [tuple(map(int, row.split())) for row in stream]


def random_plant(model_case, rng):
    cards = list(range(7))
    q = rng.sample(cards, len(cards))
    blank = Case(7, 2, {}, {0: cards}, [], [], model_case.lm, model_case.source_model)
    rows = [cards, list(rng.choice([row for row in permutations(cards)
                                    if row != tuple(cards) and legal_row(row, 7, blank.readers, 1)]))]
    text = [[m % 2, *(rng.randrange(2) for _ in range(rng.randint(11, 18)))] for m in range(9)]
    blank.ciphertext = encrypt(blank.packet(), q, rows, text)
    blank.crib = [line[:4] + [None] * (len(line)-4) for line in text]
    return blank, dict(q=q, T=rows, plaintext=text)


def toy(full_path, short_path, deadline):
    rng = Random(SEED)
    example, short = map(parse, (full_path, short_path))
    generated, plant = random_plant(example, rng)
    fixtures = dict(historical=(example, compatible_keys(example)),
                    short=(short, compatible_keys(short)),
                    random=(generated, compatible_keys(generated)))
    output = WORK / "outputs"
    queries = []
    for tag, (case, keys) in fixtures.items():
        assert keys
        model = Model(case)
        search = Search(case, model)
        legal_texts = {tuple(map(tuple, key["plaintext"])) for key in keys}
        possible = [(m, i) for m, crib in enumerate(case.crib)
                    for i in range(hidden_start(crib), len(crib))]
        candidates = [(key, m, i) for key in keys for m, i in possible]

        def check_scope(query, key, message, start):
            base = key["plaintext"]
            expected = {text[message][start:] for text in legal_texts
                        if text[message][:start] == tuple(base[message][:start]) and
                        all(text[m] == tuple(line) for m, line in enumerate(base) if m != message)}
            stem = output / f"toy_{tag}_{query}"
            best, stat = search.span(key, message, start, stem, deadline)
            actual = alternatives(stat["log"]["path"])
            assert stat["stop"] == "EXHAUSTED" and len(set(actual)) == stat["fillings"] == len(actual)
            assert set(actual) == expected
            expected_score = max(model.score([list(other) if m != message else base[m][:start]+list(tail)
                                             for m, other in enumerate(base)])
                                 for tail in expected)
            assert model.score(best["plaintext"]) == expected_score
            queries.append(dict(fixture=tag, m=message+1, s=start, legal=len(actual),
                                elapsed=stat["elapsed"], nodes=stat["nodes"],
                                filling_log=stat["log"]))

        for query, candidate in enumerate(rng.sample(candidates, min(16, len(candidates)))):
            check_scope(query, *candidate)
        if tag == "short":
            # Force an oracle query with a second legal text in the same
            # scope, regardless of what the random sample happened to draw.
            for key, message, start in candidates:
                base = key["plaintext"]
                if any(t[message][start:] != tuple(base[message][start:]) and
                       t[message][:start] == tuple(base[message][:start]) and
                       all(t[m] == tuple(line) for m, line in enumerate(base) if m != message)
                       for t in legal_texts):
                    check_scope("multiple", key, message, start)
                    assert queries[-1]["legal"] > 1
                    break
            else:
                raise AssertionError("short toy lost its multi-filling control")

    case, keys = fixtures["random"]
    assert plant in keys
    model = Model(case)
    search = Search(case, model)
    fixed = []
    for m, crib in enumerate(case.crib):
        best, stat = search.span(plant, m, hidden_start(crib), output / f"fixed_point_{m}", deadline)
        assert stat["stop"] == "EXHAUSTED" and best == plant
        fixed.append(dict(message=m+1, fillings=stat["fillings"], elapsed=stat["elapsed"]))

    bad_row = list(range(case.n))
    assert bad_row != plant["T"][1] and legal_row(bad_row, case.n, case.readers, 1)
    wrong = plant | {"T": [plant["T"][0], bad_row]}
    assert any(a != b for a, b in zip(encrypt(case.packet(), wrong["q"], wrong["T"], wrong["plaintext"]),
                                      case.ciphertext, strict=True))
    try:
        physical(case.packet(), wrong, wrong["plaintext"], case.names, case.moves)
    except AssertionError:
        pass
    else:
        raise AssertionError("wrong legal row passed physical replay")
    masks = search.masks.copy()
    masks[case.n:2*case.n] = [1 << ((site+1) % case.n) for site in bad_row]
    _, stat = search.span(plant, 0, hidden_start(case.crib[0]), output / "wrong_row", deadline, masks)
    assert stat["stop"] in ("INCONSISTENT_FIXED", "EXHAUSTED") and stat["fillings"] == 0
    write(output / "toys.json", dict(status="PASS", seed=SEED, checks=len(queries), queries=queries,
                                     fixture_keys={tag: len(keys) for tag, (_, keys) in fixtures.items()},
                                     fixed_points=fixed, wrong_legal_row=stat["stop"]))


def existence(tag, packet, root, seed, deadline, query=None):
    case = parse(packet)
    base = read(seed)["witness"]
    message = 7
    start = hidden_start(case.crib[message])
    mode = "existence" if query is None else "membership"
    output = WORK / "outputs" / f"{mode}_{tag}"
    search = Search(case, Model(case), read(root))
    goal = () if query is None else read(query)["suffix"]
    _, stat = search.span(base, message, start, output, deadline, forced_tail=goal)
    write(output.with_suffix(".json"), stat | {"size": len(base["plaintext"][message])-start,
                                                "message": message+1, "start_index": start})


if __name__ == "__main__":
    mode, *args, end = sys.argv[1:]
    if mode == "toy":
        toy(*args, float(end))
    elif mode == "membership":
        *args, query = args
        existence(*args, float(end), query)
    else:
        existence(*args, float(end))
