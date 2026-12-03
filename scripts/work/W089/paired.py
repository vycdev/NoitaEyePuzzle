"""Generate, score and reveal the frozen W089 paired cohort in separate steps."""

import argparse
import math
import platform
import random
import secrets
from pathlib import Path

from decoys import (
    BOOK_NUMBERS,
    GENERATED,
    LENGTHS,
    RESULTS,
    LanguageModel,
    WindowDraws,
    book_runes,
    control_invariants,
    file_hash,
    read_json,
    score_side,
    sha256,
    try_decoy,
    write_json,
)


FILES = {
    name: GENERATED / f"main.{name}.json"
    for name in ("input", "evaluator", "seal")
}


def code_hashes():
    here = Path(__file__).parent
    return {name: file_hash(here / name) for name in ("paired.py", "decoys.py")}


def prepare():
    side_seed = secrets.token_bytes(32)
    side_rng = random.Random(int.from_bytes(side_seed, "big"))
    inputs = {"side_seed_commitment": sha256(side_seed), "code": code_hashes(), "books": {}}
    evaluator = {"side_seed": side_seed.hex(), "books": {}}
    for language, number in BOOK_NUMBERS.items():
        runes, digest = book_runes(language)
        source_seed = 8900000 + number
        decoy_seed = 8910000 + number
        source_rng = random.Random(source_seed)
        decoy_rng = random.Random(decoy_seed)
        windows = WindowDraws(runes[25:])
        packets, answers = [], []
        for _ in range(16):
            original, decoy, offsets, attempts = [], [], [], []
            for width in LENGTHS:
                body, offset = windows.draw(width, source_rng)
                vertices, attempt = try_decoy(list(body), decoy_rng)
                control = "".join(vertices)
                control_invariants(body, control)
                original.append(body)
                decoy.append(control)
                offsets.append(offset)
                attempts.append(attempt)
            side = side_rng.randrange(2)
            choices = [original, decoy]
            if side:
                choices.reverse()
            packets.append(choices)
            answers.append(dict(original=side, offsets=offsets, attempts=attempts))
        inputs["books"][language] = dict(train=runes[:25], pairs=packets)
        evaluator["books"][language] = dict(
            answers=answers,
            book_sha256=digest,
            train_lengths=list(map(len, runes[:25])),
            test_lengths=list(map(len, runes[25:])),
            source_seed=source_seed,
            decoy_seed=decoy_seed,
        )
    write_json(FILES["evaluator"], evaluator)
    inputs["evaluator_sha256"] = file_hash(FILES["evaluator"])
    write_json(FILES["input"], inputs)


def score():
    inputs = read_json(FILES["input"])
    assert inputs["code"] == code_hashes()
    seal = {"input_sha256": file_hash(FILES["input"]), "books": {}}
    for language, book in inputs["books"].items():
        models = [LanguageModel(book["train"], order) for order in (1, 2, 3)]
        scored = []
        for sides in book["pairs"]:
            assert tuple(map(len, sides[0])) == tuple(map(len, sides[1])) == LENGTHS
            for first, second in zip(*sides):
                control_invariants(first, second)
            scores = [[[model.score(body) for body in side] for side in sides] for model in models]
            assert scores[0][0] == scores[0][1] and scores[1][0] == scores[1][1]
            totals = [list(map(math.fsum, by_side)) for by_side in scores]
            assert totals[0][0] == totals[0][1] and totals[1][0] == totals[1][1]
            scored.append(dict(totals=totals, body_scores=scores, selected=score_side(totals[2])))
        seal["books"][language] = scored
    write_json(FILES["seal"], seal)


def reveal():
    seal = read_json(FILES["seal"])
    assert seal["input_sha256"] == file_hash(FILES["input"])
    inputs = read_json(FILES["input"])
    assert inputs["code"] == code_hashes()
    assert inputs["evaluator_sha256"] == file_hash(FILES["evaluator"])
    evaluator = read_json(FILES["evaluator"])
    side_seed = bytes.fromhex(evaluator["side_seed"])
    assert sha256(side_seed) == inputs["side_seed_commitment"]
    side_rng = random.Random(int.from_bytes(side_seed, "big"))
    books = {}
    for language in BOOK_NUMBERS:
        book = evaluator["books"][language]
        rows = []
        for answer, scores, pair in zip(
            book["answers"], seal["books"][language], inputs["books"][language]["pairs"]
        ):
            original = answer["original"]
            assert side_rng.randrange(2) == original
            other = 1 - original
            changes = [sum(a != b for a, b in zip(left, right)) for left, right in zip(*pair)]
            assert all((attempt is not None) == bool(n) for attempt, n in zip(answer["attempts"], changes))
            rows.append(dict(
                **answer,
                **scores,
                changes=changes,
                original_margin=scores["totals"][2][original] - scores["totals"][2][other],
            ))
        ties = sum(row["selected"] is None for row in rows)
        wins = sum(row["selected"] == row["original"] for row in rows)
        non_ties = len(rows) - ties
        label_tail = sum(math.comb(non_ties, k) for k in range(wins, non_ties + 1)) / 2**non_ties
        books[language] = dict(
            **{key: value for key, value in book.items() if key != "answers"},
            rows=rows,
            wins=wins,
            ties=ties,
            losses=non_ties - wins,
            fair_label_tail=label_tail,
        )
    write_json(RESULTS / "paired.json", dict(
        python=platform.python_version(),
        hashes={name: file_hash(path) for name, path in FILES.items()},
        source_hashes=code_hashes(),
        evaluator_seed=side_seed.hex(),
        lengths=LENGTHS,
        books=books,
        qualified=all(book["wins"] >= 14 for book in books.values()),
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "score", "reveal"))
    args = parser.parse_args()
    {"prepare": prepare, "score": score, "reveal": reveal}[args.step]()


if __name__ == "__main__":
    main()
