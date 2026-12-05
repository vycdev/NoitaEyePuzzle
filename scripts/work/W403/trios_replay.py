"""Rebuild, score and inspect the sealed three-passage packet menus."""

from bisect import bisect_left
from collections import Counter, defaultdict
import math
import random
import time

from replay import SIZE, independent_winner, literal_score, readable_slice, separate_books
from screen import BULK, LANGUAGE, OUT, ROOT, pin, read, utc, write

WIDTHS = (98, 117, 136)
TAIL_WIDTHS = (74, 93, 112)
COUNTS = ((95, 114, 133), (37, 37, 37))
ARMS = ("linked", "recombined")


def ordered_locations(section, reserved, widths, seam):
    text, word_offsets = section
    bounds = set(word_offsets)
    assert word_offsets == sorted(bounds)

    def starts(width):
        return [i for i in word_offsets if i + width <= len(text)
                and (not seam or i + 24 in bounds)
                and reserved.isdisjoint(range(i, i + width))]

    first, second, third = (starts(width) for width in widths)
    out = []
    for a in first:
        a_end = a + widths[0]
        b_idx = bisect_left(second, a_end)
        if b_idx >= len(second) or second[b_idx] > a_end + 40:
            continue
        b = second[b_idx]
        b_end = b + widths[1]
        c_idx = bisect_left(third, b_end)
        if c_idx < len(third) and third[c_idx] <= b_end + 40:
            out.append([a, b, third[c_idx]])
    return out


def reconstruct(books):
    used = {source: defaultdict(set) for source in books}
    primary = read(BULK / "primary_scores.json.gz")
    for lang, by_width in primary["calibration"].items():
        selection = used[f"epic_{lang.lower()}"]
        for width, rows in by_width.items():
            for row in rows:
                n, start = row["loc"]
                selection[n].update(range(start, start + int(width)))
    for row in primary["rows"]:
        n, start = row["root"]
        used[row["source"]][n].update(range(start, start + row["width"]))
    for row in read(BULK / "seam_scores.json.gz"):
        if row["starts"] is not None:
            selection = used[row["source"]]
            for i, n in enumerate(row["chapters"]):
                pos = row["starts"][i]
                selection[n].update(range(pos, pos + row["width"]))
    return used


def scores(texts, judge):
    lanes = list(map(judge, texts))
    packet = [
        [math.fsum(term * weight for term, weight in zip(values, COUNTS[mode])) / sum(COUNTS[mode])
         if None not in values else None
         for values in ([lanes[i][mode][lang] for i in range(3)] for lang in range(2))]
        for mode in range(2)
    ]
    return packet, lanes


def snippets(section, positions, widths):
    return [section[0][start:start + width] for start, width in zip(positions, widths)]


def occupy(used, proposed):
    portions = [range(i, i + width) for i, width in zip(proposed, WIDTHS)]
    for cells in portions:
        assert used.isdisjoint(cells)
        used.update(cells)


def calibration(declared, books, occupancies, judge):
    limits = {}
    for language, index in zip(SIZE, range(2)):
        source = f"epic_{language.lower()}"
        used = occupancies[source]
        mat = []
        for slot, row in enumerate(declared[language]):
            possibilities = [(n, packet) for n in range(17, 26)
                             for packet in ordered_locations(books[source][n], used[n], WIDTHS, True)]
            seed = f"20261205:W403:trio:cal:{language}:{slot}:root"
            chapter, starts = random.Random(seed).choice(possibilities)
            assert [chapter, starts] == [row["chapter"], row["starts"]]
            occupy(used[chapter], starts)
            parts = snippets(books[source][chapter], starts, WIDTHS)
            packet, _ = scores(parts, judge)
            assert packet == row["scores"]
            mat.append(packet)
        assert len(mat) == 32
        limits[language] = [sorted(matrix[mode][index] for matrix in mat)[3] for mode in range(2)]
    return limits


def placements_audit(rows, books, used):
    source = rows[0]["source"]
    first = 1 if source == "tales_fi" else 26
    possible = {n: ordered_locations(books[n], used[n], WIDTHS, True) for n in range(first, 51)}
    seed = f"20261205:W403:trio:test:{source}:sections"
    chapters = random.Random(seed).sample([n for n, items in possible.items() if items], 16)
    assert [row["chapter"] for row in rows] == chapters and len(chapters) == len(set(chapters))
    for k, row in enumerate(rows):
        n = row["chapter"]
        seed = f"20261205:W403:trio:test:{source}:{k}:root"
        starts = random.Random(seed).choice(possible[n])
        assert starts == row["starts"] and k == row["slot"]
        assert row["donor"] == chapters[(k + 1) % 16]
        occupy(used[n], starts)


def audit_donor(row, donor_book, occupied):
    n = row["donor"]
    candidates = ordered_locations(donor_book, occupied[n], TAIL_WIDTHS, False)
    first, positions = {}, {}
    clean = row["text"]
    for starts in candidates:
        tails = tuple(snippets(donor_book, starts, TAIL_WIDTHS))
        if tuple(tail != original[24:] for tail, original in zip(tails, clean)) != (True, True, True):
            continue
        positions.setdefault(tails, starts)
    assert len(positions) == row["pool"]
    if len(positions) < 64:
        assert row["status"] == "unavailable"
        return
    assert row["status"] == "complete"
    seed = f"20261205:W403:trio:test:{row['source']}:{row['slot']}:donor"
    drawn = random.Random(seed).sample(list(positions), 64)
    assert len(set(drawn)) == 64 and list(map(positions.__getitem__, drawn)) == row["donor_starts"]
    for i, tails in enumerate(drawn):
        first[i] = [prefix[:24] + tail for prefix, tail in zip(clean, tails)]
    assert list(first.values()) == row["menus"]["linked"]["offers"]
    recombined = [[first[i][0], first[(i + 21) % 64][1], first[(i + 42) % 64][2]]
                  for i in range(64)]
    assert row["menus"]["recombined"]["offers"] == recombined
    for lane in range(3):
        assert Counter(trio[lane] for trio in first.values()) == Counter(trio[lane] for trio in recombined)


def review_rows(review, row, books):
    groups = {}
    for arm in ARMS:
        menu = row["menus"][arm]
        for mode, pick in enumerate(menu["selected"]):
            i = pick["slot"]
            candidate = tuple(menu["offers"][i])
            if candidate in groups:
                groups[candidate]["choices"].append([arm, mode, pick["accept"]])
                continue
            slots = [i] * 3 if arm == "linked" else [i, (i + 21) % 64, (i + 42) % 64]
            segments = []
            for lane, start in enumerate(row["starts"]):
                donor = row["donor_starts"][slots[lane]][lane]
                segments.append([readable_slice(books[row["chapter"]], start, 24),
                                 readable_slice(books[row["donor"]], donor, TAIL_WIDTHS[lane])])
            assert tuple("".join((a + b).split()) for a, b in segments) == candidate
            detail = {"id": f"{len(review) + 1:03d}", "root": [row["source"], row["slot"]],
                      "choices": [[arm, mode, pick["accept"]]], "segments": segments}
            groups[candidate] = detail
            review.append(detail)


def analyze(data, books, occupied, judge, cut):
    results = {}
    review = []
    for source in LANGUAGE:
        group = [row for row in data if row["source"] == source]
        sections, locked = books[source], occupied[source]
        placements_audit(group, sections, locked)
        known = tuple(SIZE).index(LANGUAGE[source])
        totals = {"roots": len(group), "complete": 0, "clean": defaultdict(Counter),
                  "arms": {arm: defaultdict(Counter) for arm in ARMS}}
        for row in group:
            assert row["text"] == snippets(sections[row["chapter"]], row["starts"], WIDTHS)
            assert (row["clean"], row["clean_lanes"]) == scores(row["text"], judge)
            for mode in range(2):
                call = independent_winner([row["clean"]], cut, mode)
                stats = totals["clean"][mode]
                stats["accept"] += call["accept"]
                stats["nominate"] += call["lang"] == LANGUAGE[source]
            audit_donor(row, sections[row["donor"]], locked)
            if row["status"] != "complete":
                continue
            totals["complete"] += 1
            review_rows(review, row, sections)
            for arm, menu in row["menus"].items():
                assert len(menu["offers"]) == 64
                for i, bodies in enumerate(menu["offers"]):
                    assert scores(bodies, judge) == (menu["scores"][i], menu["lanes"][i])
                for mode in range(2):
                    stats = totals["arms"][arm][mode]
                    choice = independent_winner(menu["scores"], cut, mode)
                    assert choice == menu["selected"][mode]
                    stats["best64_accept"] += choice["accept"]
                    stats["best64_nominate"] += choice["lang"] == LANGUAGE[source]
                    stats["first_accept"] += independent_winner(menu["scores"][:1], cut, mode)["accept"]
                    lane_best = [max(bundle[lane][mode][known] for bundle in menu["lanes"])
                                 for lane in range(3)]
                    upper = math.fsum(s * n for s, n in zip(lane_best, COUNTS[mode])) / sum(COUNTS[mode])
                    best = max(item[mode][known] for item in menu["scores"])
                    assert best <= upper
                    stats["assembly_slack_nats_per_term"] += upper - best
                    stats["strict_clean_rank_wins"] += row["clean"][mode][known] > best
                    stats["best_slots_tied"] += choice["ties"] > 1
        results[source] = totals
    return results, review


def main():
    start = time.perf_counter()
    freeze_path = OUT / "trios_freeze.json"
    seal = read(OUT / "trios_seal.json")
    assert pin(freeze_path) == seal["freeze"]
    for relative, expected in read(freeze_path)["code"].items():
        assert pin(ROOT / relative) == expected
    path = BULK / "trios_scores.json.gz"
    assert pin(path) == seal["bulk"][str(path.relative_to(ROOT))]
    bulk = read(path)
    books = separate_books()
    evaluate, _ = literal_score(books)
    used = reconstruct(books)
    cuts = calibration(bulk["calibration"], books, used, evaluate)
    assert list(cuts.values()) == bulk["cutoffs"]
    results, review = analyze(bulk["rows"], books, used, evaluate, cuts)
    assert sum(group["roots"] for group in results.values()) == 48
    output = BULK / "trios_review.json.gz"
    write(output, review)
    write(OUT / "trios_replay.json", {
        "utc": utc(), "trios_seal": pin(OUT / "trios_seal.json"), "roots": 48,
        "review_unique": len(review), "cutoffs": cuts, "cells": results,
        "bulk": {str(output.relative_to(ROOT)): pin(output)},
        "wall_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()
