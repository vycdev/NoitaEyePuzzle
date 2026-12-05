"""Exhaust the matched same-section donor banks for primary validation roots."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import math
import statistics
import time

from enroll import free, histogram, sections
from protocol import (
    BULK, EPS, METHODS, NOTE, OUT, ROOT, SOURCE_PATHS, digest, phase_path, pins,
    read, utc, verify, verify_freeze, write,
)
from replay import make_models, maxima, parse, shape, value
from score import PALETTES, RANK, counts_for, jaccard, load_w372, local_mean, tables_for, types

ARMS = ("first_letter", "first_three")
INPUTS = BULK / "donor_banks.json.gz"
SCORES = BULK / "donor_scores.json.gz"
EXAMPLES = BULK / "donor_review.txt"


def frozen_roots():
    packet = read(phase_path("validation", "menus"))
    truth = read(phase_path("validation", "truth"))
    spans = defaultdict(list)
    for row in truth:
        source = row["id"].split("/")[1]
        for n, start in row["roots"]:
            spans[source, n].append((start, start + 32))
    return list(zip(packet, truth)), spans


def enroll():
    wall = time.perf_counter()
    verify_freeze()
    verify(read(OUT / "input_seal.json")["bulk"])
    section = NOTE.read_text().split("### Follow-up 5", 1)[1]
    section = section.split("\n### Follow-up ", 1)[0].split("\n## Results\n", 1)[0].strip()
    write(OUT / "donor_freeze.json", {
        "utc": utc(), "protocol_sha256": digest(section.encode()),
        "primary": pins(OUT / f for f in ("input_seal.json", "score_seal.json", "decision_seal.json")),
        "code": pins([ROOT / "scripts/work/W421/donor_bank.py"]),
    })
    books = {source: sections(source, relative) for source, relative in SOURCE_PATHS.items()}
    records, used = frozen_roots()
    inputs = []
    for row, key in records:
        source = row["source"]
        roots = key["roots"]
        col = key["column_order"]["natural"].index(0)
        originals = [row["offers"]["natural"][i] for i in (col, 1 - col)]
        banned = set(map("".join, originals))
        bank = []
        for (n, _), target in zip(roots, originals):
            section = books[source][n]
            head = "".join(target)[:3]
            kind = histogram(target)
            choices = {}
            for start in range(len(section) - 19):
                tail = section[start:start + 20]
                if (tail[0][0] != head[0] or histogram(tail) != kind
                        or not free(start, 20, used[source, n]) or "".join(tail) in banned):
                    continue
                choices.setdefault(tail, start)
            bank.append([{"start": start, "text": tail, "three": "".join(tail)[:3] == head}
                         for tail, start in choices.items()])
        inputs.append({"id": row["id"], "source": source, "openers": row["openers"], "bank": bank})
    write(INPUTS, inputs)
    write(OUT / "donor_inputs.json", {
        "utc": utc(), "freeze": pins([OUT / "donor_freeze.json"]), "bulk": pins([INPUTS]),
        "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/donor_bank.py enroll",
    })


def score():
    wall = time.perf_counter()
    receipt = read(OUT / "donor_inputs.json")
    verify(receipt["freeze"])
    verify(receipt["bulk"])
    docs_path = BULK / "document_frequencies.json.gz"
    key = str(docs_path.relative_to(ROOT))
    verify({key: read(OUT / "score_seal.json")["bulk"][key]})
    docs = read(docs_path)
    table = tables_for(counts_for(load_w372()))
    outputs = []
    for row in read(INPUTS):
        source, heads = row["source"], row["openers"]
        lang = "EN" if source == "epic_en" else "FI"

        def encode(words):
            return tuple(RANK[c] for token in words for c in token if c in RANK and RANK[c] < PALETTES[lang])

        result = {}
        for method in METHODS:
            if method == "w403":
                head_seq = list(map(encode, heads))
                matrices = [[[local_mean(h + encode(entry["text"]), table[lang]) for entry in bank]
                             for bank in row["bank"]] for h in head_seq]
            else:
                weights = defaultdict(lambda: 1 + math.log(17), {
                    kind: 1 + math.log(17 / (n + 1)) for kind, n in docs[source][method].items()
                })
                head_types = [types(h, method) for h in heads]
                matrices = [[[jaccard(h, types(entry["text"], method), weights) for entry in bank]
                             for bank in row["bank"]] for h in head_types]
            result[method] = matrices
        maxima_by_arm = {}
        for arm in ARMS:
            ids = [[i for i, option in enumerate(bank) if arm == "first_letter" or option["three"]]
                   for bank in row["bank"]]
            maxima_by_arm[arm] = None
            if all(ids):
                maxima_by_arm[arm] = {
                    method: max(
                        (max(weights[0][d][i] for i in ids[d])
                         + max(weights[1][1 - d][j] for j in ids[1 - d])) / 2
                        for d in (0, 1)
                    ) for method, weights in result.items()
                }
        outputs.append({"id": row["id"], "scores": result, "maxima": maxima_by_arm})
    write(SCORES, outputs)
    write(OUT / "donor_score_seal.json", {
        "utc": utc(), "inputs": pins([OUT / "donor_inputs.json"]), "bulk": pins([SCORES]),
        "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/donor_bank.py score",
    })


def rebuild(book, grounds, spans):
    head = "".join(grounds)[:3]
    wanted = shape(grounds)
    occupied = {i for lo, hi in spans for i in range(lo, hi)}
    for start in range(len(book) - 19):
        candidate = book[start:start + 20]
        if candidate[0][0] == head[0] and shape(candidate) == wanted and occupied.isdisjoint(range(start, start + 20)):
            yield start, candidate, "".join(candidate)[:3] == head


def record_review(stream, label, head, offers):
    stream.append(label)
    for h, t in zip(head, offers):
        stream.append(" ".join(h) + " | " + " ".join(t))
    stream.append("")


def replay():
    wall = time.perf_counter()
    verify_freeze()
    original = read(OUT / "score_seal.json")
    verify(original["bulk"])
    for f in ("donor_inputs.json", "donor_score_seal.json"):
        verify(read(OUT / f)["bulk"])
    cutoffs = read(OUT / "decision_seal.json")["cutoffs"]
    census, used = frozen_roots()
    primary = read(phase_path("validation", "scores"))
    books = parse()
    idf, tetra = make_models(books)
    stats, counts, sizes = defaultdict(Counter), Counter(), defaultdict(list)
    four = defaultdict(Counter)
    examples, sampled = [], set()
    inputs, score = read(INPUTS), read(SCORES)
    assert len(inputs) == len(score) == len(census) == len(primary)
    biggest_error = 0.0
    for packet, recorded, (row, key), baseline in zip(inputs, score, census, primary):
        uid, source, heads = packet["id"], packet["source"], packet["openers"]
        assert uid == recorded["id"] == row["id"] == key["id"] == baseline["id"] and heads == row["openers"]
        col = key["column_order"]["natural"].index(0)
        natural = [row["offers"]["natural"][i] for i in (col, 1 - col)]
        banned = set(map("".join, natural))
        chapter_scoring = "epic_en" if source == "epic_en" else "epic_fi"
        banks = []
        for (n, _), authentic in zip(key["roots"], natural):
            unique = set()
            rebuilt = []
            for start, tail, same in rebuild(books[source][n], authentic, used[source, n]):
                t = tuple(tail)
                if t not in unique and "".join(t) not in banned:
                    unique.add(t)
                    rebuilt.append({"start": start, "text": tail, "three": same})
            banks.append(rebuilt)
        assert banks == packet["bank"]
        for arm in ARMS:
            index = [[i for i, item in enumerate(bank) if arm == "first_letter" or item["three"]]
                     for bank in banks]
            any_pair = all(index)
            counts[source, arm, "pairs"] += 1
            counts[source, arm, "complete"] += any_pair
            choice_count = 2 * len(index[0]) * len(index[1])
            sizes[source, arm, "joint_assignments"].append(choice_count)
            sizes[source, arm, "tails_per_chapter"].extend(map(len, index))
            if not any_pair:
                assert recorded["maxima"][arm] is None
        for method in METHODS:
            model = tetra[chapter_scoring] if method == "w403" else idf[source][method]
            matrix = [[[value(h, t["text"], model, method) for t in bank] for bank in banks] for h in heads]
            for a, b in zip(matrix, recorded["scores"][method]):
                for x, y in zip(a, b):
                    assert len(x) == len(y)
                    error = max((abs(left - right) for left, right in zip(x, y)), default=0)
                    biggest_error = max(biggest_error, error)
                    assert error < 1e-14
                    counts["scores", "all", "cells"] += len(x)
            for arm in ARMS:
                if recorded["maxima"][arm] is None:
                    continue
                available = [[i for i, v in enumerate(bank) if arm == "first_letter" or v["three"]] for bank in banks]
                choices = [((left, right, d), (matrix[0][d][left] + matrix[1][1 - d][right]) / 2)
                           for d in (0, 1) for left, right in product(available[d], available[1 - d])]
                best = max(v for _, v in choices)
                optimum = [assignment for assignment, v in choices if best - v <= EPS]
                assert abs(best - recorded["maxima"][arm][method]) < 1e-14
                state = stats[source, arm, method]
                state["available"] += 1
                state["tied_maxima"] += len(optimum) != 1
                accept = best >= cutoffs[source][method] - EPS
                state["accepted"] += accept
                summary = source, arm, method
                if accept and len(optimum) == 1 and summary not in sampled:
                    sampled.add(summary)
                    left, right, d = optimum[0]
                    record_review(examples, f"{uid} {arm} {method} {best:.8f}", heads,
                                  [banks[d][left]["text"], banks[1 - d][right]["text"]])
            donor_order = key["column_order"].get("same_section")
            if donor_order:
                donor_col = donor_order.index(0)
                donor = [row["offers"]["same_section"][i] for i in (donor_col, 1 - donor_col)]
                totals = four[source, method]
                row_wins = []
                for i, h in enumerate(heads):
                    raw = [value(h, t, model, method) for t in natural + donor]
                    longest = maxima(raw)
                    authentic = longest == [i]
                    chapter = all(j % 2 == i for j in longest)
                    donor_chapter = maxima(raw[2:]) == [i]
                    old_true = baseline["arms"]["natural"][method]["matrix"][i]
                    old_wrong = baseline["arms"]["same_section"][method]["matrix"][i]
                    assert raw == [old_true[col], old_true[1 - col], old_wrong[donor_col], old_wrong[1 - donor_col]]
                    totals["authentic_rows"] += authentic
                    totals["chapter_rows"] += chapter
                    totals["donor_chapter_rows"] += donor_chapter
                    row_wins.append((authentic, chapter, donor_chapter))
                totals["pairs"] += 1
                for name, wins in zip(("authentic", "chapter", "donor_chapter"), zip(*row_wins)):
                    totals[name + "_both_rows"] += all(wins)
            old = baseline["arms"]["natural"][method]
            if (method == "word" and old["assignments"] == [col]
                    and old["row_picks"] != [[col], [1 - col]] and (source, "split") not in sampled):
                sampled.add((source, "split"))
                record_review(examples, f"{uid} full-word joint true, row disagreement, authentic", heads, natural)
                record_review(examples, f"{uid} full-word joint true, row disagreement, crossed", heads, natural[::-1])
    with EXAMPLES.open("x", encoding="utf-8") as file:
        file.write("\n".join(examples))
    results = {}
    for source in SOURCE_PATHS:
        results[source] = {
            "four_tails": {method: dict(four[source, method]) for method in METHODS}, "banks": {},
        }
        for arm in ARMS:
            entry = results[source]["banks"][arm] = {
                name: counts[source, arm, name] for name in ("pairs", "complete")
            }
            for name in ("tails_per_chapter", "joint_assignments"):
                samples = sizes[source, arm, name]
                entry[name] = [min(samples), statistics.median(samples), max(samples)]
                entry["total_" + name] = sum(samples)
            entry["scores"] = {method: dict(stats[source, arm, method]) for method in METHODS}
    write(OUT / "donor_replay.json", {
        "utc": utc(), "score_seal": pins([OUT / "donor_score_seal.json"]), "bulk": pins([EXAMPLES]),
        "cells": counts["scores", "all", "cells"], "max_cell_error": biggest_error, "results": results,
        "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/donor_bank.py replay",
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("enroll", "score", "replay"))
    stage = parser.parse_args().stage
    {"enroll": enroll, "score": score, "replay": replay}[stage]()
