"""Independent book, support, score and maximum audit for the W403 seal."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import itertools
import math
from pathlib import Path
import random
import re
import time
import unicodedata

from screen import BULK, OUT, ROOT, TALES, pin, read, utc, write

ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
MODEL = {"EN": "epic_en", "FI": "epic_fi"}
SIZE = {"EN": 26, "FI": 29}
SOURCES = {
    "epic_en": "data/reference_texts/kalevala_english_pg5186.txt",
    "epic_fi": "data/reference_texts/kalevala_finnish_pg7000.txt",
    "tales_fi": TALES,
}
WIDTHS = (98, 117, 136)
ARM_NAMES = ("bigram", "trigram", "splice")
WORD = re.compile("[A-ZÅÄÖ]+")


def separate_books():
    books = {}
    for source, relative in SOURCES.items():
        lines = (ROOT / relative).read_text(encoding="utf-8-sig").splitlines()
        if source == "epic_en":
            stop = lines.index("EPILOGUE")
            markers = [i for i in range(stop) if lines[i].rstrip().startswith("RUNE ")
                       and lines[i].rstrip().endswith(".")]
            assert len(markers) == 50 and all(lines[i + 1].strip() for i in markers)
            starts = [i + 2 for i in markers]
        elif source == "epic_fi":
            stop = next(i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG"))
            markers = []
            for i, line in enumerate(lines[:stop]):
                parts = line.split()
                indent = len(line) - len(line.lstrip(" "))
                if (2 <= indent <= 4 and len(parts) == 2 and parts[1] == "runo"
                        and parts[0].istitle()):
                    markers.append(i)
            starts = [i + 1 for i in markers]
        else:
            stop = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's "))
            markers = [lines.index(f"{i}.", 0, stop) for i in range(1, 51)]
            assert markers == sorted(markers)
            starts = []
            for marker in markers:
                title = marker + 1
                while not lines[title].strip():
                    title += 1
                while lines[title].strip():
                    title += 1
                starts.append(title)
        assert len(starts) == len(markers) == 50
        books[source] = {}
        for n, (lo, hi) in enumerate(zip(starts, markers[1:] + [stop]), 1):
            letters = "".join(lines[lo:hi])
            # Newlines separate words even in verse with no punctuation.
            words = WORD.findall(unicodedata.normalize("NFC", "\n".join(lines[lo:hi])).upper())
            if source == "epic_en":
                words = [piece for word in words for piece in re.findall("[A-Z]+", word)]
            assert words and letters
            offsets = list(itertools.accumulate([0] + [len(word) for word in words]))
            books[source][n] = ("".join(words), offsets[:-1])
    return books


def place(source, stage, sections):
    used = {n: set() for n in sections}
    locations = {}
    for width in WIDTHS:
        if stage == "cal":
            plan = [n for n in range(17, 26) for _ in range(3 + int(n <= 21))]
        else:
            seed = f"20261205:W403:sections:{source}:{width}"
            plan = random.Random(seed).sample(range(1 if source == "tales_fi" else 26, 51), 16)
        loc = []
        for slot, n in enumerate(plan):
            original, offsets = sections[n]
            word_starts = set(offsets)
            possible = [a for a in range(len(original) - width + 1)
                        if a in word_starts and a + 24 in word_starts
                        and used[n].isdisjoint(range(a, a + width))]
            seed = f"20261205:W403:root:{stage}:{source}:{width}:{slot}"
            start = random.Random(seed).choice(possible)
            used[n].update(range(start, start + width))
            loc.append([n, start])
        locations[width] = loc
    return locations, used


def literal_score(books):
    counts, contexts = {}, {}
    for lang, source in MODEL.items():
        counts[lang], contexts[lang] = Counter(), Counter()
        for n in range(1, 17):
            seq, _ = books[source][n]
            for stop in range(4, len(seq) + 1):
                gram = seq[stop - 4:stop]
                counts[lang][gram] += 1
                contexts[lang][gram[:-1]] += 1

    @lru_cache(maxsize=None)
    def value(gram, lang):
        return math.log((counts[lang][gram] + 1) / (contexts[lang][gram[:-1]] + SIZE[lang]))

    def evaluate(text):
        results = []
        for region in (text, text[-40:]):
            vector = []
            for lang in SIZE:
                if set(region) <= set(ABC[:SIZE[lang]]):
                    vector.append(math.fsum(value(region[i:i + 4], lang)
                                            for i in range(len(region) - 3)) / (len(region) - 3))
                else:
                    vector.append(None)
            results.append(vector)
        return results

    return evaluate, {lang: sum(table.values()) for lang, table in counts.items()}


def determinant(matrix):
    if not matrix:
        return 1
    prev, sign = 1, 1
    for i in range(len(matrix) - 1):
        try:
            pivot = next(j for j in range(i, len(matrix)) if matrix[j][i])
        except StopIteration:
            return 0
        if pivot != i:
            matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
            sign = -sign
        divisor = matrix[i][i]
        for j in range(i + 1, len(matrix)):
            for k in range(i + 1, len(matrix)):
                value, remainder = divmod(divisor * matrix[j][k] - matrix[j][i] * matrix[i][k], prev)
                assert remainder == 0
                matrix[j][k] = value
            matrix[j][i] = 0
        prev = divisor
    return sign * matrix[-1][-1]


def euler_size(seq):
    """Directed matrix-tree count with labelled-edge multiplicities removed."""
    counts = Counter(zip(seq[:-1], seq[1:]))
    out = Counter(seq[:-1])
    vertices = sorted(set(seq) - {seq[-1]})
    matrix = [[out[left] - counts[left, left] if left == right else -counts[left, right]
               for right in vertices] for left in vertices]
    numerator = determinant(matrix) * math.prod(
        math.factorial(out[v] - 1 + (v == seq[-1])) for v in set(seq)
    )
    denominator = math.prod(math.factorial(m) for m in counts.values())
    result, remainder = divmod(numerator, denominator)
    assert not remainder and result >= 1
    return result


def tiny_census():
    from screen import first_departure

    def exhaust(seq):
        residual = Counter(zip(seq, seq[1:]))

        def extend(start, remaining):
            if remaining == 0:
                return int(start == seq[-1])
            total = 0
            for edge in residual:
                if edge[0] == start and residual[edge] > 0:
                    residual[edge] -= 1
                    total += extend(edge[1], remaining - 1)
                    residual[edge] += 1
            return total

        return extend(seq[0], len(seq) - 1)

    n = 0
    for width in range(2, 9):
        for text in itertools.product("AB" if width > 6 else "ABC", repeat=width):
            for seq in (text, tuple(zip(text, text[1:]))):
                support = exhaust(seq)
                assert support == euler_size(seq)
                assert (support > 1) == (first_departure(seq) is not None)
                n += 1
    return n


def independent_winner(vectors, thresholds, mode):
    candidates = []
    for i, vector in enumerate(vectors):
        for lang, value in zip(SIZE, vector[mode]):
            if value is not None:
                candidates.append((value, i, lang))
    candidates.sort(key=lambda row: (-row[0], row[1], row[2]))
    value, i, lang = candidates[0]
    tied_slots = len({j for v, j, _ in itertools.takewhile(lambda row: row[0] == value, candidates)})
    return {"slot": i, "lang": lang, "value": value,
            "accept": value >= thresholds[lang][mode], "ties": tied_slots}


def table_counts(text, n):
    return Counter(map("".join, zip(*(text[i:] for i in range(n)))))


def validate_witness(seq, witness):
    i, other = witness
    assert other != seq[i + 1]
    required = Counter(zip(seq[i:], seq[i + 1:]))
    assert required[seq[i], other] > 0
    intermediate = seq[:i + 1] + [other]
    required[seq[i], other] -= 1
    # Greedy Hierholzer from the certified divergence verifies exact completion.
    outgoing = defaultdict(list)
    for (a, b), size in required.items():
        outgoing[a].extend([b] * size)
    backtrack, stack = [], [other]
    while stack:
        while outgoing[stack[-1]]:
            next_vertex = outgoing[stack[-1]].pop()
            stack.append(next_vertex)
        backtrack.append(stack.pop())
    trail = intermediate[:-1] + backtrack[::-1]
    assert len(trail) == len(seq) and trail[-1] == seq[-1] and trail != seq
    assert Counter(zip(trail, trail[1:])) == Counter(zip(seq, seq[1:]))


def verify_menu(row, arm, menu, sections, used, donor_n, evaluate):
    original = row["text"]
    width = row["width"]
    offers = menu["offers"]
    if arm == "splice":
        assert donor_n != row["root"][0] and donor_n == menu["donor"]
        donor, offsets = sections[donor_n]
        available = {}
        for start in offsets:
            end = start + width - 24
            if end <= len(donor) and used[donor_n].isdisjoint(range(start, end)):
                suffix = donor[start:end]
                if suffix != original[24:] and suffix not in available:
                    available[suffix] = start
        assert menu["pool"] == len(available)
        if menu["status"] == "complete":
            tickets = random.Random(f"20261205:W403:menu:{row['id']}:splice")
            tails = tickets.sample(list(available), 64)
            assert offers == [original[:24] + tail for tail in tails]
            assert menu["starts"] == [available[tail] for tail in tails]
        else:
            assert len(available) < 64 and not offers and menu["status"] == "unavailable"
        support = len(available)
    else:
        n = 2 if arm == "bigram" else 3
        keep = n - 1
        seq = [original[i:i + keep] for i in range(24, width - keep + 1)]
        support = euler_size(seq) - 1
        if support:
            validate_witness(seq, menu["witness"])
            assert menu["status"] in {"complete", "unknown"}
        else:
            assert menu["status"] == "immobile" and not offers
        assert len(set(offers)) <= support
        exact = [table_counts(original, k) for k in range(1, n + 1)]
        for candidate in offers:
            assert candidate[:24 + keep] == original[:24 + keep]
            assert candidate[-keep:] == original[-keep:]
            assert exact == [table_counts(candidate, k) for k in range(1, n + 1)]
        assert len(menu.get("attempts", [])) == len(offers)
        assert all(1 <= attempt <= 512 for attempt in menu.get("attempts", []))
    if menu["status"] == "complete":
        assert len(offers) == 64
    for candidate, scores in zip(offers, menu["scores"]):
        assert len(candidate) == width and candidate != original and candidate[:24] == original[:24]
        independently = evaluate(candidate)
        assert scores == independently, (row["id"], arm, scores, independently)
    assert len(offers) == len(menu["scores"])
    return support


def readable_slice(section, start, width):
    body, offsets = section
    bounds = [start] + [n for n in offsets if start < n < start + width] + [start + width]
    return " ".join(body[a:b] for a, b in zip(bounds, bounds[1:]))


def inspect_offers(review, row, arm, menu, sections):
    number, start = row["root"]
    opening = readable_slice(sections[number], start, 24)
    original = readable_slice(sections[number], start + 24, row["width"] - 24)
    recs = {}
    for mode, pick in zip(("whole", "tail"), menu["selected"]):
        slot = pick["slot"]
        text = menu["offers"][slot]
        if text in recs:
            recs[text]["methods"][mode] = pick["accept"]
            continue
        if arm == "splice":
            donor_start = menu["starts"][slot]
            continuation = readable_slice(sections[menu["donor"]], donor_start, row["width"] - 24)
        else:
            continuation = text[24:]
        item = {"id": f"{len(review) + 1:03d}", "root": row["id"], "arm": arm,
                "methods": {mode: pick["accept"]}, "opening": opening,
                "continuation": continuation, "original": original,
                "changed": sum(a != b for a, b in zip(row["text"], text))}
        recs[text] = item
        review.append(item)


def summarize(rows, cuts, support):
    receipt = {}
    groups = itertools.groupby(rows, key=lambda row: (row["source"], row["width"]))
    for (source, width), cell_iter in groups:
        cell = list(cell_iter)
        true = "EN" if source == "epic_en" else "FI"
        lang_index = list(SIZE).index(true)
        limits = {lang: cuts[lang][str(width)] for lang in SIZE}
        stats = {"n": len(cell), "clean": {}, "arms": {}}
        for mode, method in enumerate(("whole", "tail")):
            picks = [independent_winner([row["clean"]], limits, mode) for row in cell]
            stats["clean"][method] = {
                "accepted": sum(pick["accept"] for pick in picks),
                "correct_language": sum(pick["lang"] == true for pick in picks),
                "joint": sum(pick["accept"] and pick["lang"] == true for pick in picks),
                "true_language_accepted": sum(row["clean"][mode][lang_index] >= limits[true][mode]
                                              for row in cell),
            }
        for arm in ARM_NAMES:
            menus = [row["menus"][arm] for row in cell]
            offered = [menu for menu in menus if menu["status"] == "complete"]
            outcome = {
                "states": dict(Counter(menu["status"] for menu in menus)),
                "support": [support[row["id"]][arm] for row in cell],
                "distinct": [len(set(menu["offers"])) for menu in offered],
            }
            for mode, method in enumerate(("whole", "tail")):
                all_slots = [[independent_winner([s], limits, mode) for s in menu["scores"]]
                             for menu in offered]
                picks = [menu["selected"][mode] for menu in offered]
                naive = [row for row in cell if row["menus"][arm]["status"] == "immobile"]
                outcome[method] = {
                    "max_accepted": sum(pick["accept"] for pick in picks),
                    "max_correct_language": sum(pick["lang"] == true for pick in picks),
                    "true_language_accepted_max": sum(any(
                        scores[mode][lang_index] >= limits[true][mode] for scores in menu["scores"]
                    ) for menu in offered),
                    "first_accepted": sum(slots[0]["accept"] for slots in all_slots),
                    "all_slots_accepted": sum(pick["accept"] for slots in all_slots for pick in slots),
                    "any_slot_accepted": sum(any(pick["accept"] for pick in slots) for slots in all_slots),
                    "max_tie": sum(pick["ties"] > 1 for pick in picks),
                    "distinct_max_tie": sum(len({
                        text for text, slot in zip(menu["offers"], slots) if slot["value"] == pick["value"]
                    }) > 1 for menu, slots, pick in zip(offered, all_slots, picks)),
                    "immobile_identity_accepts": sum(
                        independent_winner([row["clean"]], limits, mode)["accept"] for row in naive),
                }
            stats["arms"][arm] = outcome
        receipt[f"{source}/{width}"] = stats
    return receipt


def main():
    start = time.perf_counter()
    seal = read(OUT / "primary_seal.json")
    assert pin(OUT / "primary_freeze.json") == seal["freeze"]
    for path, expected in seal["bulk"].items():
        assert pin(ROOT / path) == expected
    for path, expected in seal["sources"].items():
        assert pin(ROOT / path) == expected
    for path, expected in read(OUT / "primary_freeze.json")["code"].items():
        assert pin(ROOT / path) == expected
    raw = read(BULK / "primary_scores.json.gz")
    books = separate_books()
    evaluate, training_totals = literal_score(books)
    assert training_totals == seal["training_grams"]
    for lang, by_width in raw["calibration"].items():
        source = MODEL[lang]
        locations, _ = place(source, "cal", books[source])
        for width, rows in by_width.items():
            assert [row["loc"] for row in rows] == locations[int(width)]
            for row in rows:
                n, start_pos = row["loc"]
                text = books[source][n][0][start_pos:start_pos + int(width)]
                assert evaluate(text) == row["scores"]
            index = list(SIZE).index(lang)
            for mode in range(2):
                ordered = sorted(row["scores"][mode][index] for row in rows)
                assert ordered[3] == raw["cutoffs"][lang][width][mode]
    picks = {source: place(source, "test", sections) for source, sections in books.items()}
    supports, review = {}, []
    for row in raw["rows"]:
        source, width, slot = row["id"].split("/")
        assert row["source"] == source and row["width"] == int(width)
        locations, occupied = picks[source]
        root, start_pos = locations[int(width)][int(slot)]
        assert row["root"] == [root, start_pos]
        assert row["text"] == books[source][root][0][start_pos:start_pos + int(width)]
        assert row["clean"] == evaluate(row["text"])
        donor = locations[int(width)][(int(slot) + 1) % 16][0]
        cuts = {lang: raw["cutoffs"][lang][width] for lang in SIZE}
        supports[row["id"]] = {}
        for arm, menu in row["menus"].items():
            supports[row["id"]][arm] = verify_menu(row, arm, menu, books[source], occupied,
                                                   donor, evaluate)
            if menu["status"] == "complete":
                for mode in range(2):
                    assert menu["selected"][mode] == independent_winner(menu["scores"], cuts, mode)
                inspect_offers(review, row, arm, menu, books[source])
    assert len({row["id"] for row in raw["rows"]}) == 144
    receipt = {
        "utc": utc(), "primary_seal": pin(OUT / "primary_seal.json"),
        "tiny_exact": tiny_census(), "cutoffs": raw["cutoffs"],
        "clean_calibration_n": sum(len(rows) for by_width in raw["calibration"].values()
                                   for rows in by_width.values()),
        "roots": len(raw["rows"]), "review_unique": len(review),
        "review_methods": sum(len(item["methods"]) for item in review),
        "offered_slots": sum(len(m["offers"]) for row in raw["rows"] for m in row["menus"].values()),
        "cells": summarize(raw["rows"], raw["cutoffs"], supports),
        "wall_seconds": time.perf_counter() - start,
    }
    review_path = BULK / "primary_review.json.gz"
    write(review_path, review)
    receipt["bulk"] = {str(review_path.relative_to(ROOT)): pin(review_path)}
    write(OUT / "primary_replay.json", receipt)


if __name__ == "__main__":
    main()
