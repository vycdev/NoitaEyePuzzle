"""Extend the n-gram type and score ladder using fresh disjoint book windows."""

import argparse
import math
import random
import statistics
import time
from pathlib import Path

from context_types import exhaustive_type_check, optimize_type, query_for, type_size
from decoys import (
    BOOK_NUMBERS,
    GENERATED,
    LENGTHS,
    RESULTS,
    TOLERANCE,
    LanguageModel,
    WindowDraws,
    book_runes,
    control_invariants,
    file_hash,
    read_json,
    write_json,
)


FILES = {name: GENERATED / f"contexts.{name}.json" for name in ("input", "evaluator", "seal")}
ORDERS = range(2, 8)


def code_hashes():
    here = Path(__file__).parent
    names = ("decoys.py", "transition_search.py", "context_types.py", "contexts.py")
    return {name: file_hash(here / name) for name in names}


def prepare():
    primary = read_json(RESULTS / "paired.json")
    bank = read_json(RESULTS / "uniform_banks.json")
    optimized = read_json(RESULTS / "optimized.json")
    input_rows = dict(code=code_hashes(), books={})
    heldout = {}
    for language, number in BOOK_NUMBERS.items():
        runes, _ = book_runes(language)
        used = primary["books"][language]["rows"] + bank["batches"][language]["packets"] + optimized["books"][language]["packets"]
        windows = WindowDraws(runes[25:], (offset for row in used for offset in row["offsets"]))
        seed = 8980000 + number
        rng = random.Random(seed)
        packets, answers = [], []
        for _ in range(16):
            selected = [windows.draw(width, rng) for width in LENGTHS]
            original, offsets = zip(*selected)
            packets.append({str(order): [query_for(body, order) for body in original] for order in ORDERS})
            answers.append(dict(original=original, offsets=offsets))
        input_rows["books"][language] = dict(train=runes[:25], packets=packets)
        heldout[language] = dict(seed=seed, packets=answers)
    write_json(FILES["evaluator"], heldout)
    input_rows["evaluator_sha256"] = file_hash(FILES["evaluator"])
    write_json(FILES["input"], input_rows)


def solve():
    checks = exhaustive_type_check()
    print(f"Exact type counts checked on {checks['classes']} finite classes.", flush=True)
    inputs = read_json(FILES["input"])
    assert inputs["code"] == code_hashes()
    seal = dict(input_sha256=file_hash(FILES["input"]), units=checks, books={})
    started = time.monotonic()
    for language, book in inputs["books"].items():
        models = {n: LanguageModel(book["train"], n) for n in range(3, 9)}
        rows = []
        for packet in book["packets"]:
            row = {}
            for order in ORDERS:
                bodies = []
                for query in packet[str(order)]:
                    if time.monotonic() - started >= 720:
                        break
                    result = optimize_type(query, models[order + 1])
                    result["type_size"] = str(type_size(query["grams"], query["end"]))
                    bodies.append(result)
                if len(bodies) == len(LENGTHS):
                    row[str(order)] = bodies
            rows.append(row)
            if len(rows) % 4 == 0:
                print(f"{language}: processed {len(rows)}/16 context-ladder packets.", flush=True)
        seal["books"][language] = rows
    seal["elapsed_seconds"] = time.monotonic() - started
    write_json(FILES["seal"], seal)


def summarize(rows, order):
    results = [row["orders"][str(order)] for row in rows if str(order) in row["orders"]]
    return dict(
        packets=len(results),
        type_singletons=sum(x["singletons"] for x in results),
        bodies=sum(len(x["changes_by_body"]) for x in results),
        capped_bodies=sum(x["capped_bodies"] for x in results),
        type_log2_median=statistics.median(x["log2_packet_type_size"] for x in results) if results else None,
        material_strict_wins=sum(x["material_strict_win"] for x in results),
        changed_positions_median=statistics.median(sum(x["changes_by_body"]) for x in results) if results else None,
        source_wins_by_model={
            score: sum(x["optimized_margins"][str(score)] < -TOLERANCE for x in results)
            for score in range(order + 1, 9)
        },
        score_medians={
            score: statistics.median(x["optimized_margins"][str(score)] for x in results) if results else None
            for score in range(order + 1, 9)
        },
    )


def reveal():
    inputs = read_json(FILES["input"])
    seal = read_json(FILES["seal"])
    assert inputs["code"] == code_hashes()
    assert inputs["evaluator_sha256"] == file_hash(FILES["evaluator"])
    assert seal["input_sha256"] == file_hash(FILES["input"])
    heldout = read_json(FILES["evaluator"])
    result = {}
    for language, book in heldout.items():
        models = {n: LanguageModel(inputs["books"][language]["train"], n) for n in range(3, 9)}
        rows = []
        strongest = None
        for i, (answer, packet) in enumerate(zip(book["packets"], seal["books"][language])):
            original = answer["original"]
            original_scores = {n: model.packet(original) for n, model in models.items()}
            row = dict(offsets=answer["offsets"], orders={})
            for matched, witnesses in packet.items():
                order = int(matched)
                bodies = [witness["text"] for witness in witnesses]
                for source, control in zip(original, bodies):
                    control_invariants(source, control, order)
                differences = [sum(a != b for a, b in zip(left, right)) for left, right in zip(original, bodies)]
                margins = {str(n): models[n].packet(bodies) - original_scores[n] for n in range(order + 1, 9)}
                primary_margin = margins[str(order + 1)]
                qualifies = primary_margin > 1e-6 and 4 * sum(differences) >= sum(LENGTHS)
                sizes = [int(witness["type_size"]) for witness in witnesses]
                row["orders"][matched] = dict(
                    optimized_margins=margins,
                    changes_by_body=differences,
                    singletons=sizes.count(1),
                    capped_bodies=sum(w["cap_reason"] is not None for w in witnesses),
                    log2_packet_type_size=math.fsum(map(math.log2, sizes)),
                    material_strict_win=qualifies,
                )
                if qualifies:
                    rank = (order, primary_margin, -i)
                    if strongest is None or rank > strongest[0]:
                        strongest = (rank, original, bodies)
            rows.append(row)
        if strongest is not None:
            (order, margin, position), original, bodies = strongest
            print(f"{language}, matched order {order}, packet {1 - position}, gain {margin:.3f} nats")
            for left, right in zip(original, bodies):
                print(left)
                print(right)
        result[language] = dict(
            seed=book["seed"],
            packets=rows,
            summary={order: summarize(rows, order) for order in ORDERS},
            strongest=strongest[0] if strongest else None,
        )
    write_json(RESULTS / "contexts.json", dict(
        hashes={name: file_hash(path) for name, path in FILES.items()},
        source_hashes=code_hashes(),
        elapsed_seconds=seal["elapsed_seconds"],
        units=seal["units"],
        books=result,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "solve", "reveal"))
    args = parser.parse_args()
    {"prepare": prepare, "solve": solve, "reveal": reveal}[args.step]()


if __name__ == "__main__":
    main()
