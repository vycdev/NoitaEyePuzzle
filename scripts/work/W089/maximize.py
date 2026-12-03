"""Prepare graph-only inputs, seal optimized alternatives, and reveal originals."""

import argparse
import itertools
import math
import random
import time
from collections import Counter, defaultdict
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
    write_json,
)
from transition_search import SCALE, TransitionGraph, minimum_assignment


FILES = {name: GENERATED / f"maximize.{name}.json" for name in ("input", "evaluator", "seal")}


def code_hashes():
    here = Path(__file__).parent
    names = ("decoys.py", "transition_search.py", "maximize.py")
    return {name: file_hash(here / name) for name in names}


def inventory(body):
    return Counter(body[i : i + 2] for i in range(len(body) - 1))


def tiny_controls():
    rng = random.Random(8970201)
    assignment_checks, infeasible = 0, 0
    for size in range(1, 6):
        for _ in range(24):
            matrix = [[rng.randrange(-100, 101) if rng.random() > 0.25 else None
                       for _ in range(size)] for _ in range(size)]
            optimum = None
            for selection in itertools.permutations(range(size)):
                weights = [matrix[i][col] for i, col in enumerate(selection)]
                if all(value is not None for value in weights):
                    score = sum(weights)
                    optimum = score if optimum is None else min(optimum, score)
            actual = minimum_assignment(matrix)
            if optimum is None:
                infeasible += 1
                assert actual is None
            else:
                assert len(set(actual)) == size
                assert sum(matrix[i][col] for i, col in enumerate(actual)) == optimum
            assignment_checks += 1

    graph_checks = 0
    occupied_groups = 0
    nontrivial_optima = 0
    difficult_relaxations = 0
    all_strings = 0
    for alphabet, limit in (("AB", 8), ("ABC", 6)):
        weights = {"".join(gram): rng.randrange(-1000, 1001) for gram in itertools.product(alphabet, repeat=3)}
        classes = defaultdict(list)
        for width in range(2, limit + 1):
            for letters in itertools.product(alphabet, repeat=width):
                body = "".join(letters)
                pairs = Counter(zip(letters, letters[1:]))
                classes[letters[0], letters[-1], tuple(sorted(pairs.items()))].append(body)
                all_strings += 1
        for (start, end, pairs), bodies in classes.items():
            spec = {"".join(key): value for key, value in pairs}
            truth = max(sum(weights[body[i : i + 3]] for i in range(len(body) - 2)) for body in bodies)
            if len(bodies) > 1:
                occupied_groups += 1
            result = TransitionGraph(spec, start, end, weights.__getitem__).optimize()
            assert result["lower"] == result["upper"] == truth and result["text"] in bodies
            difficult_relaxations += result["root_bound"] > truth
            nontrivial_optima += result["root_patch"] < truth
            graph_checks += 1
    return dict(
        assignment_checks=assignment_checks,
        infeasible_assignments=infeasible,
        words_enumerated=all_strings,
        table_and_endpoint_classes=graph_checks,
        classes_with_alternatives=occupied_groups,
        root_bounds_above_true_optimum=difficult_relaxations,
        root_patch_below_true_optimum=nontrivial_optima,
    )


def prepare():
    primary = read_json(RESULTS / "paired.json")
    banks = read_json(RESULTS / "uniform_banks.json")
    inputs = dict(code=code_hashes(), books={})
    evaluator = {}
    for language, number in BOOK_NUMBERS.items():
        runes, _ = book_runes(language)
        earlier = primary["books"][language]["rows"] + banks["batches"][language]["packets"]
        windows = WindowDraws(runes[25:], (offset for row in earlier for offset in row["offsets"]))
        seed = 8960000 + number
        rng = random.Random(seed)
        queries, answers = [], []
        for _ in range(16):
            original, offsets = zip(*(windows.draw(width, rng) for width in LENGTHS))
            queries.append([dict(pairs=inventory(body), start=body[0], end=body[-1]) for body in original])
            answers.append(dict(original=original, offsets=offsets))
        inputs["books"][language] = dict(train=runes[:25], packets=queries)
        evaluator[language] = dict(seed=seed, packets=answers)
    write_json(FILES["evaluator"], evaluator)
    inputs["evaluator_sha256"] = file_hash(FILES["evaluator"])
    write_json(FILES["input"], inputs)


def solve():
    unit_receipt = tiny_controls()
    print(f"Finite controls passed for {unit_receipt['table_and_endpoint_classes']} trail classes.", flush=True)
    inputs = read_json(FILES["input"])
    assert inputs["code"] == code_hashes()
    seal = dict(input_sha256=file_hash(FILES["input"]), units=unit_receipt, books={})
    for language, book in inputs["books"].items():
        model = LanguageModel(book["train"], 3)
        weight = lambda gram: round(SCALE * model.log(tuple(gram)))
        rows = []
        started = time.monotonic()
        for packet in book["packets"]:
            bodies = []
            for query in packet:
                result = TransitionGraph(query["pairs"], query["start"], query["end"], weight).optimize()
                candidate = result["text"]
                assert inventory(candidate) == query["pairs"]
                assert candidate[0] == query["start"] and candidate[-1] == query["end"]
                score = model.score(candidate)
                tolerance = max(0, len(candidate) - 2) / (2 * SCALE)
                assert abs(result["lower"] / SCALE - score) <= tolerance + 1e-10
                bodies.append(dict(**result, real_score=score, rounding_allowance=tolerance))
            rows.append(bodies)
            if len(rows) % 4 == 0:
                print(f"{language}: sealed computation progress {len(rows)}/16 packets.", flush=True)
        seal["books"][language] = dict(packets=rows, seconds=time.monotonic() - started)
    write_json(FILES["seal"], seal)


def reveal():
    inputs = read_json(FILES["input"])
    seal = read_json(FILES["seal"])
    assert inputs["code"] == code_hashes()
    assert inputs["evaluator_sha256"] == file_hash(FILES["evaluator"])
    assert seal["input_sha256"] == file_hash(FILES["input"])
    evaluator = read_json(FILES["evaluator"])
    books = {}
    for language, answers in evaluator.items():
        model = LanguageModel(inputs["books"][language]["train"], 3)
        rows = []
        for answer, packet in zip(answers["packets"], seal["books"][language]["packets"]):
            original = answer["original"]
            original_scores = [model.score(body) for body in original]
            changes = []
            for source, other in zip(original, packet):
                text = other["text"]
                control_invariants(source, text)
                changes.append(sum(a != b for a, b in zip(source, text)))
            difference = math.fsum(other["real_score"] - score for other, score in zip(packet, original_scores))
            rows.append(dict(
                offsets=answer["offsets"],
                original_scores=original_scores,
                controls=[{key: value for key, value in body.items() if key != "text"} for body in packet],
                changes=changes,
                optimized_margin=difference,
                material_strict_win=difference > 1e-6 and 4 * sum(changes) >= sum(LENGTHS),
            ))
        strongest = max(range(len(rows)), key=lambda i: rows[i]["optimized_margin"])
        print(f"{language}, largest gain, packet {strongest + 1}, original / optimized control")
        for source, other in zip(answers["packets"][strongest]["original"], seal["books"][language]["packets"][strongest]):
            print(source)
            print(other["text"])
        books[language] = dict(
            packets=rows,
            seed=answers["seed"],
            strongest=strongest,
            optimizer_seconds=seal["books"][language]["seconds"],
        )
    write_json(RESULTS / "optimized.json", dict(
        books=books,
        hashes={name: file_hash(path) for name, path in FILES.items()},
        source_hashes=code_hashes(),
        units=seal["units"],
        integer_scale=SCALE,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "solve", "reveal"))
    args = parser.parse_args()
    {"prepare": prepare, "solve": solve, "reveal": reveal}[args.step]()


if __name__ == "__main__":
    main()
