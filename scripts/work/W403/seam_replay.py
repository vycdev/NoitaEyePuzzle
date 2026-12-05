"""Verify every W403 seam packet, score and structural equality independently."""

from collections import Counter, defaultdict
import random
import time

from replay import (SIZE, independent_winner, literal_score, place, readable_slice,
                    separate_books, table_counts)
from screen import BULK, OUT, ROOT, pin, read, utc, write

TOLERANCE = 1e-12


def starts(section, used, width):
    body, offsets = section
    offsets_set = set(offsets)
    return [i for i in offsets if i + 24 in offsets_set and i + width <= len(body)
            and used.isdisjoint(range(i, i + width))]


def partner_pools(section, offsets, width):
    text = section[0]
    pools = defaultdict(list)
    for i in offsets:
        pools[text[i + 21:i + 24]].append(i)
    return pools


def verify_draw(row, sections, used):
    arm, source, width, slot = (row[k] for k in ("arm", "source", "width", "slot"))
    n1, n2 = row["chapters"]
    first, second = sections[n1], sections[n2]
    all_right = starts(second, used[n2], width)
    pools = partner_pools(second, all_right, width)

    def valid(i):
        state = first[0][i + 21:i + 24]
        if arm == "matched":
            possible = pools[state]
        else:
            possible = [j for j in all_right if second[0][j + 21:j + 24] != state]
        return [j for j in possible if first[0][i + 24:i + width] != second[0][j + 24:j + width]]

    candidates = []
    for i in starts(first, used[n1], width):
        # Distinct states are usually abundant in the unmatched arm. Existence
        # can short-circuit without materializing the full cross product.
        head_end = first[0][i + 21:i + 24]
        tail = first[0][i + 24:i + width]
        right = pools[head_end] if arm == "matched" else all_right
        if any((second[0][j + 21:j + 24] == head_end) == (arm == "matched")
               and second[0][j + 24:j + width] != tail for j in right):
            candidates.append(i)
    if not candidates:
        assert row["starts"] is None
        return
    seed = f"20261205:W403:seam:pair:{arm}:{source}:{width}:{slot}"
    stream = random.Random(seed)
    i = stream.choice(candidates)
    j = stream.choice(valid(i))
    assert [i, j] == row["starts"]
    used[n1].update(range(i, i + width))
    used[n2].update(range(j, j + width))
    opening_a, opening_b = first[0][i:i + 24], second[0][j:j + 24]
    tail_a, tail_b = first[0][i + 24:i + width], second[0][j + 24:j + width]
    assert (opening_a[-3:] == opening_b[-3:]) == (arm == "matched")
    assert row["texts"] == [[opening_a + tail_a, opening_a + tail_b],
                            [opening_b + tail_a, opening_b + tail_b]]


def sign(value):
    return int(value > TOLERANCE) - int(value < -TOLERANCE)


def structural_audit(row):
    matrix = row["texts"]
    counts = [[table_counts(text, 4) for text in entry] for entry in matrix]
    matched_counts = counts[0][0] + counts[1][1] == counts[0][1] + counts[1][0]
    if row["arm"] == "matched":
        assert matched_counts
    assert matrix[0][0][-40:] == matrix[1][0][-40:]
    assert matrix[1][1][-40:] == matrix[0][1][-40:]
    scores = row["scores"]
    assert scores[0][0][1] == scores[1][0][1] and scores[1][1][1] == scores[0][1][1]
    result = {
        "matching_4gram_union": int(matched_counts),
        "identical_openers": int(matrix[0][0][:24] == matrix[1][1][:24]),
        "identical_tail_40": int(matrix[0][0][-40:] == matrix[0][1][-40:]),
    }
    for i, lang in enumerate(SIZE):
        a, b = [v[0][i] for v in scores[0]]
        c, d = [v[0][i] for v in scores[1]]
        if any(value is None for value in (a, b, c, d)):
            continue
        left, right = a - b, c - d
        delta = left - right
        if row["arm"] == "matched":
            assert abs(delta) < TOLERANCE and sign(left) == sign(right)
        result[lang] = {
            "nonzero_seam_interaction": int(sign(delta) != 0),
            "absolute_seam_interaction": abs(delta),
            "sum_3_crossing_terms_delta": abs(delta) * (row["width"] - 3),
            "authentic_in_both_first": int(sign(left) > 0 and sign(right) < 0),
            "authentic_in_neither_first": int(sign(left) < 0 and sign(right) > 0),
            "ties_at_either": int(sign(left) == 0 or sign(right) == 0),
        }
    return result


def decide(row, cuts, mode):
    scores = row["scores"]
    known = 0 if row["source"] == "epic_en" else 1
    lang = tuple(SIZE)[known]
    positive, false = {route: 0 for route in ("deployed", "known")}, {route: 0 for route in ("deployed", "known")}
    winners = 0
    for i, vectors in enumerate(scores):
        selected = independent_winner(vectors, cuts, mode)
        assert selected == row["picks"][i][mode]
        winners += int(selected["slot"] == i)
        for j, vector in enumerate(vectors):
            destination = positive if i == j else false
            destination["deployed"] += independent_winner([vector], cuts, mode)["accept"]
            destination["known"] += vector[mode][known] >= cuts[lang][mode]
    if mode == 1:
        assert positive == false and winners == 1
    if row["arm"] == "matched" and mode == 0:
        assert false["known"] >= positive["known"] - 1
    return {"clean": positive, "switched": false, "natural_wins_out_of_two": winners}


def aggregate(receipts):
    result = {}
    for key, rows in receipts.items():
        done = [row for row in rows if row is not None]
        stats = {"available_pairs": len(done), "unavailable_pairs": len(rows) - len(done)}
        for field in ("matching_4gram_union", "identical_openers", "identical_tail_40"):
            stats[field] = sum(row[field] for row in done)
        by_lang = {}
        for lang in SIZE:
            eligible = [row[lang] for row in done if lang in row]
            by_lang[lang] = {"pairs": len(eligible)}
            for field in ("nonzero_seam_interaction", "authentic_in_both_first",
                          "authentic_in_neither_first", "ties_at_either"):
                by_lang[lang][field] = sum(row[field] for row in eligible)
            by_lang[lang]["max_absolute_seam_interaction"] = max(
                (row["absolute_seam_interaction"] for row in eligible), default=None
            )
        stats["seam_audit"] = by_lang
        for mode in ("whole", "tail"):
            stats[mode] = {
                pos: {route: sum(row[mode][pos][route] for row in done) for route in ("deployed", "known")}
                for pos in ("clean", "switched")
            }
            stats[mode]["natural_wins"] = sum(row[mode]["natural_wins_out_of_two"] for row in done)
        result[key] = stats
    return result


def main():
    start = time.perf_counter()
    book = separate_books()
    evaluate, _ = literal_score(book)
    used = {source: place(source, "test", sections)[1] for source, sections in book.items()}
    path = BULK / "seam_scores.json.gz"
    seal = read(OUT / "seam_seal.json")
    freeze_path = OUT / "seam_freeze.json"
    assert pin(freeze_path) == seal["freeze"]
    for relative, expected in read(freeze_path)["code"].items():
        assert pin(ROOT / relative) == expected
    assert pin(path) == seal["bulk"][str(path.relative_to(ROOT))]
    cuts = read(OUT / "primary_replay.json")["cutoffs"]
    receipts, review = defaultdict(list), []
    for row in read(path):
        arm, source, width, slot = (row[k] for k in ("arm", "source", "width", "slot"))
        n = 12 if arm == "matched" else 6
        seed = f"20261205:W403:seam:chapters:{arm}:{source}:{width}"
        population = range(1 if source == "tales_fi" else 26, 51)
        plan = random.Random(seed).sample(population, n * 2)
        assert plan[slot * 2:slot * 2 + 2] == row["chapters"]
        key = f"{arm}/{source}/{width}"
        verify_draw(row, book[source], used[source])
        if row["starts"] is None:
            receipts[key].append(None)
            continue
        assert [[evaluate(text) for text in group] for group in row["texts"]] == row["scores"]
        result = structural_audit(row)
        local_cuts = {lang: cuts[lang][str(width)] for lang in SIZE}
        for mode, name in enumerate(("whole", "tail")):
            result[name] = decide(row, local_cuts, mode)
        receipts[key].append(result)
        halves = [[readable_slice(book[source][n], at, 24),
                   readable_slice(book[source][n], at + 24, width - 24)]
                  for n, at in zip(row["chapters"], row["starts"])]
        review.append({"id": f"{len(review) + 1:03d}", "cell": key, "halves": halves})
    assert sum(map(len, receipts.values())) == seal["pairs"] == 162
    review_path = BULK / "seam_review.json.gz"
    write(review_path, review)
    write(OUT / "seam_replay.json", {
        "utc": utc(), "seam_seal": pin(OUT / "seam_seal.json"),
        "pairs": len(review), "scored_texts": len(review) * 4,
        "cells": aggregate(receipts), "bulk": {str(review_path.relative_to(ROOT)): pin(review_path)},
        "wall_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()
