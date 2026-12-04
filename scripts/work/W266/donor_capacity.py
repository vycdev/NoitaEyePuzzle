"""Upper bounds on the number of disjoint source tracts with a legal donor."""

import bisect
import time
from collections import Counter, defaultdict
from functools import lru_cache

from donor_census import overlaps
from fresh_cohort import reserve
from generate_packets import books, crib_for, swap_menu
from grade import independent_book
from literal import encrypt
from setup_w266 import (BOUNDARY, CORPORA, EXCESSES, PREFIX, RESULTS, SOURCE_WIDTH, WARM,
                        WORK, no_doubles, partition, save, tagged, utc)

DENSITIES = {n: density for density, matches in EXCESSES.items() for n in matches}


def local_profile(texts, places):
    clusters = defaultdict(list)
    for word, positions in places.items():
        for rune, at in positions:
            full = texts[rune]
            if at - 6 >= 0 and at + len(word) + 6 <= len(full):
                clusters[word, partition(full[at - 6:at + len(word) + 6])].append((rune, at))
    return {key: row for key, row in clusters.items() if len({r for r, _ in row}) > 1}


def scan(corpus, picker=crib_for):
    texts, tokens, places, alphabet = corpus
    clusters = local_profile(texts, places)
    found, counts = {}, Counter()
    for rune in range(26, 51):
        full = texts[rune]
        for start in range(len(full) - SOURCE_WIDTH + 1):
            counts["checked_starts"] += 1
            text = full[start:start + SOURCE_WIDTH]
            tags = tagged(text)
            density = DENSITIES.get(BOUNDARY - WARM - len(set(tags[WARM:BOUNDARY])))
            if density is None or not no_doubles(tags):
                continue
            crib = picker(text, tokens[rune], start)
            if crib is None:
                continue
            j, word = crib
            pinned, visible = swap_menu(tags, crib)
            if not visible or len(pinned) > 3 * len(alphabet) - 2:
                continue
            counts[density] += 1
            window = slice(j - 6, j + len(word) + 6)
            key = word, partition(text[window])
            glyph_pattern = partition(tags[window])
            for other, at in clusters.get(key, ()):
                d_start = at - j
                if other == rune or d_start < 0:
                    continue
                donor = texts[other][d_start:d_start + SOURCE_WIDTH]
                if (len(donor) != SOURCE_WIDTH or donor == text
                        or donor.find(word) != j or donor.rfind(word) != j):
                    continue
                dtag = tagged(donor)
                if no_doubles(dtag):
                    found[(rune, start, other, d_start)] = (
                        density, partition(dtag[window]) == glyph_pattern)
    return found, counts


def equality_mask(seq):
    """A distinct encoding of the equality relation as bits for unordered pairs."""
    return tuple(sum((seq[i] == seq[j]) << j for j in range(i)) for i in range(len(seq)))


def reverse_lookup(book, alphabet, word_only=False):
    symbols = {(ch, p): (ch, p) for ch in alphabet for p in range(3)}
    spans = defaultdict(list)
    for rune, (letters, tokens) in book.items():
        if not 26 <= rune <= 50:
            continue
        for at, word in tokens.items():
            first, final = at - 6, at + len(word) + 6
            if 6 <= len(word) <= 10 and first >= 0 and final <= len(letters):
                spans[word, equality_mask(letters[first:final])].append((rune, at))

    @lru_cache(maxsize=16384)
    def cell_record(rune, start):
        letters, words = book[rune]
        text = letters[start:start + SOURCE_WIDTH] if start >= 0 else ""
        if len(text) != SOURCE_WIDTH:
            return None
        fingerprint = encrypt(text, symbols)
        if not no_doubles(fingerprint):
            return None
        first = None
        for j in range(6, PREFIX):
            word = words.get(start + j, "")
            if not anchor_allowed(j, len(word)):
                continue
            if [i for i in range(len(text)) if text.startswith(word, i)] == [j]:
                first = j, word
                break
        density = DENSITIES.get(BOUNDARY - WARM - len(set(fingerprint[WARM:BOUNDARY])))
        fixed = set(fingerprint[:BOUNDARY])
        if first is not None:
            at, word = first
            fixed.update(fingerprint[at:at + len(word)])
        eligible = bool(set(fingerprint[BOUNDARY:PREFIX]) - fixed)
        eligible &= len(fixed) <= 3 * len(alphabet) - 2
        return text, fingerprint, first, density if eligible else None

    def anchor_allowed(j, width):
        end = j + width
        if not 6 <= width <= 10 or j < 6:
            return False
        if word_only:
            return (end <= PREFIX - 2 and end + 6 <= SOURCE_WIDTH
                    and not set(range(j, end)).intersection(range(BOUNDARY, BOUNDARY + 6)))
        return end + 6 <= BOUNDARY

    result = {}
    trial_count = 0
    for (word, _), anchors in spans.items():
        if len({rune for rune, _ in anchors}) < 2:
            continue
        for r, i in anchors:
            for j in range(6, PREFIX):
                if not anchor_allowed(j, len(word)):
                    continue
                source = cell_record(r, i - j)
                if source is None or source[2] != (j, word) or source[3] is None:
                    continue
                x, xtags, _, density = source
                ctx = slice(j - 6, j + len(word) + 6)
                for other, k in anchors:
                    if other == r:
                        continue
                    trial_count += 1
                    dest = cell_record(other, k - j)
                    if dest is None:
                        continue
                    y, ytags, _, _ = dest
                    starts = [i for i in range(len(y)) if y.startswith(word, i)]
                    if x != y and starts == [j]:
                        assert equality_mask(x[ctx]) == equality_mask(y[ctx])
                        result[r, i - j, other, k - j] = (
                            density, equality_mask(xtags[ctx]) == equality_mask(ytags[ctx]))
    return result, trial_count


def maximum_disjoint(sources):
    grouped = defaultdict(list)
    for rune, start in sorted(sources):
        grouped[rune].append(start)
    greedy, optimum = [], 0
    for rune, starts in grouped.items():
        end = -1
        table = [0]
        for i, start in enumerate(starts):
            if start >= end:
                greedy.append((rune, start))
                end = start + SOURCE_WIDTH
            previous = bisect.bisect_right(starts, start - SOURCE_WIDTH, 0, i)
            table.append(max(table[-1], 1 + table[previous]))
        optimum += table[-1]
    assert len(greedy) == optimum
    return greedy


def capacity(edges, reserved):
    output = {}
    for reserve_mode in ("none", "original_and_graft"):
        for mode in ("letters", "letters_and_glyphs"):
            for density in EXCESSES:
                sources, destinations, viable = set(), set(), 0
                for (r, at, donor_r, donor_at), (stratum, glyph) in edges.items():
                    if stratum != density or (mode == "letters_and_glyphs" and not glyph):
                        continue
                    if reserve_mode != "none" and (
                            overlaps(reserved[r], at, at + SOURCE_WIDTH)
                            or overlaps(reserved[donor_r], donor_at, donor_at + SOURCE_WIDTH)):
                        continue
                    sources.add((r, at))
                    destinations.add((donor_r, donor_at))
                    viable += 1
                source_pack = maximum_disjoint(sources)
                donor_pack = maximum_disjoint(destinations)
                output[".".join((reserve_mode, mode, density))] = {
                    "source_starts": len(sources), "donor_starts": len(destinations),
                    "edges": viable, "source_capacity": len(source_pack), "donor_capacity": len(donor_pack),
                    "upper_bound": min(len(source_pack), len(donor_pack)),
                    "source_pack": source_pack,
                }
    return output


def main():
    start, clock = utc(), time.perf_counter()
    reserved, _ = reserve()
    totals, all_edges = {}, {}
    for language in CORPORA:
        book = books(language, {})
        found, counts = scan(book)
        replayed, tested = reverse_lookup(independent_book(language), book[3])
        assert found == replayed, (language, len(found), len(replayed),
                                   set(found) - set(replayed), set(replayed) - set(found))
        totals[language] = {
            "scan": counts, "reverse_candidate_edges_checked": tested,
            "capacities": capacity(found, reserved[language]),
        }
        all_edges[language] = [[*key, *metadata] for key, metadata in sorted(found.items())]
    receipt = {"edgelist": save(WORK / "capacity_edges.json", all_edges, compact=True),
               "editions": totals, "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "donor_capacity.json", receipt)
    print({lang: {
        "scan": data["scan"], "reverse_edges": data["reverse_candidate_edges_checked"],
        "upper_bounds": {key: row["upper_bound"] for key, row in data["capacities"].items()}
    } for lang, data in totals.items()})
    print({"seconds": receipt["seconds"]})


if __name__ == "__main__":
    main()
