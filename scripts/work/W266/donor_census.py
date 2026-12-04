"""Count every eligible donor at four radii and replay token matches directly."""

import time
from collections import Counter, defaultdict
from itertools import combinations

from generate_packets import books
from grade import independent_book
from literal import encrypt
from setup_w266 import (BOUNDARY, CORPORA, RESULTS, SOURCE_WIDTH, WORK,
                        chart_table, load, no_doubles, partition, record, save, tagged, utc)

RADII = (0, 2, 4, 6)


def overlaps(intervals, start, stop):
    return any(lo < stop and start < hi for lo, hi in intervals)


def primary(source, j, word, letters, positions, intervals):
    admitted, core_matches, rejects = defaultdict(set), defaultdict(set), Counter()
    clean = source["text"]
    core = partition(tagged(clean)[:BOUNDARY])
    for rune, word_at in positions[word]:
        at = word_at - j
        if rune == source["rune"]:
            continue
        donor = letters[rune][at:at + SOURCE_WIDTH] if at >= 0 else ""
        if len(donor) != SOURCE_WIDTH or overlaps(intervals[rune], at, at + SOURCE_WIDTH):
            rejects["nonfresh_or_edge"] += 1
            continue
        if donor.find(word) != j or donor.rfind(word) != j:
            rejects["nonunique_crib"] += 1
            continue
        types = tagged(donor)
        if not no_doubles(types):
            rejects["donor_double"] += 1
            continue
        pattern = partition(types[:BOUNDARY]) == core
        for radius in RADII:
            context = slice(j - radius, j + len(word) + radius)
            if partition(clean[context]) == partition(donor[context]):
                admitted[radius].add((rune, at))
                if pattern:
                    core_matches[radius].add((rune, at))
    return admitted, core_matches, rejects


def equal_pairs(x, y):
    return all((x[i] == x[j]) == (y[i] == y[j]) for i, j in combinations(range(len(x)), 2))


def replay(source, j, word, table, book, intervals):
    solutions = {r: set() for r in RADII}
    with_core = {r: set() for r in RADII}
    baseline = encrypt(source["text"], table)
    for rune, (letters, tokens) in book.items():
        if not 26 <= rune <= 50 or rune == source["rune"]:
            continue
        for mark, word_at_mark in tokens.items():
            if word_at_mark != word:
                continue
            at = mark - j
            if at < 0 or at + SOURCE_WIDTH > len(letters):
                continue
            if overlaps(intervals[rune], at, at + SOURCE_WIDTH):
                continue
            sample = letters[at:at + SOURCE_WIDTH]
            starts = [i for i in range(len(sample)) if sample.startswith(word, i)]
            if starts != [j]:
                continue
            glyphs = encrypt(sample, table)
            if not no_doubles(glyphs):
                continue
            for radius in RADII:
                cells = slice(j - radius, j + len(word) + radius)
                if equal_pairs(sample[cells], source["text"][cells]):
                    solutions[radius].add((rune, at))
                    if equal_pairs(glyphs[:BOUNDARY], baseline[:BOUNDARY]):
                        with_core[radius].add((rune, at))
    return solutions, with_core


def main():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert inputs["observations"] == record(WORK / "packets.json")
    assert inputs["answers"] == record(WORK / "answers.json")
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "answers"))
    plants = {i: row for i, row in truth.items() if row["arm"] == "plant"}
    enrolled = defaultdict(lambda: defaultdict(list))
    for answer in plants.values():
        src = answer["source"]
        enrolled[answer["language"]][src["rune"]].append((src["start"], src["start"] + SOURCE_WIDTH))
    data = {lg: books(lg, {}) for lg in CORPORA}
    direct = {lg: independent_book(lg) for lg in CORPORA}
    logs = {(row["language"], *row["source"]): row for row in inputs["donors"]}
    counts, details = defaultdict(Counter), {}
    for ident, answer in plants.items():
        language, src, j = (answer[k] for k in ("language", "source", "crib_at"))
        word = packets[ident]["word"]
        letters, _, positions, _ = data[language]
        actual, core, rejects = primary(src, j, word, letters, positions, enrolled[language])
        table = chart_table(answer["charts"][1])
        brute, core_brute = replay(src, j, word, table, direct[language], enrolled[language])
        assert all(actual[r] == brute[r] and core[r] == core_brute[r] for r in RADII)
        log = logs[language, src["rune"], src["start"]]
        assert log["pool"] == sum(rune != src["rune"] for rune, _ in positions[word])
        assert not log["found"] or actual[6]
        for radius in RADII:
            row = counts[language, radius]
            row["matched_sources"] += bool(actual[radius])
            row["eligible_placements"] += len(actual[radius])
            row["core_matched_sources"] += bool(core[radius])
            row["core_matched_placements"] += len(core[radius])
        details[ident] = {
            "language": language, "crib": word, "pool": log["pool"],
            "attempts": log["attempts"], "main_found": log["found"],
            "full_catalogue_rejections": rejects,
            "matches": {r: len(actual[r]) for r in RADII},
            "core_matches": {r: len(core[r]) for r in RADII},
            "r6_locations": sorted(actual[6]),
        }
    aggregate = {lg: {r: counts[lg, r] for r in RADII} for lg in CORPORA}
    result = {"counts": aggregate, "sources": details, "start_utc": start, "end_utc": utc(),
              "seconds": time.perf_counter() - clock}
    save(RESULTS / "donor_census.json", result)
    print({"counts": aggregate, "seconds": result["seconds"]})


if __name__ == "__main__":
    main()
