"""Certify a finite reset neighborhood using only the 24-glyph opening."""

from collections import Counter
from itertools import combinations
from math import comb
from time import perf_counter

import replay
from trial import (
    ALPHABET, CSV_PATH, FIXED_START, J, JSON_PATH, KEYWORDS, NOTE, ORDINARY, PLANT_PHRASES,
    RESULTS, WIDTH, moves_for, no_doubles, reset, utc, write_json,
)


START_GLYPH = 66
READABLE = tuple(range(WIDTH)) + (J,)
ORIGINAL_H = (0, ALPHABET.index("K"))


def switched(deck, left, right):
    swapped = list(deck)
    swapped[left], swapped[right] = swapped[right], swapped[left]
    return swapped


def prefix_conflict(glyphs, locations, moves):
    for clock, glyph in enumerate(glyphs):
        site = locations[glyph]
        if WIDTH <= site < J:
            return clock, glyph, site
        destinations = moves[site]
        locations = {card: destinations[old] for card, old in locations.items()}
    return None


def direct_conflict(glyphs, initial_deck, h):
    deck = initial_deck
    for clock, glyph in enumerate(glyphs):
        site = deck.index(glyph)
        if site not in READABLE:
            return clock, glyph, site
        path = replay.direct_permutation(site, h, WIDTH)
        deck = replay.apply_direct(deck, path)
    return None


def controls():
    chart = list(range(J + 1))
    plants = faults = 0
    for keyword in KEYWORDS:
        base = reset(keyword, chart)
        for h in range(WIDTH):
            moves = moves_for(h)
            for entry in (h, J):
                deck = switched(base, base.index(START_GLYPH), entry)
                leading = " " if entry == J else ORDINARY[entry]
                locations = {card: site for site, card in enumerate(deck)}
                for phrase in PLANT_PHRASES:
                    text = (leading + phrase)[:FIXED_START]
                    glyphs, _ = replay.encode(text, deck, ORDINARY, h)
                    assert glyphs[0] == START_GLYPH and no_doubles(glyphs)
                    assert prefix_conflict(glyphs, locations, moves) is None
                    assert direct_conflict(glyphs, deck, h) is None
                    plants += 1
                text = (leading + PLANT_PHRASES[0])[:FIXED_START]
                glyphs, _ = replay.encode(text, deck, ORDINARY, h)
                for clock in (0, FIXED_START - 1):
                    _, prior = replay.encode(text[:clock], deck, ORDINARY, h)
                    excluded = set(glyphs[max(0, clock - 1):clock + 2])
                    site = next(i for i in range(WIDTH, J) if prior[i] not in excluded)
                    bad = glyphs.copy()
                    bad[clock] = prior[site]
                    assert no_doubles(bad)
                    expect = (clock, bad[clock], site)
                    assert prefix_conflict(bad, locations, moves) == expect
                    assert direct_conflict(bad, deck, h) == expect
                    faults += 1
    return {"nonempty_prefixes": plants, "injected_faults": faults}


def early_witness(ciphertext, physical, deck, h, moves):
    locations = {card: site for site, card in enumerate(deck)}
    failure = []
    for glyphs, rebuilt in zip(ciphertext, physical):
        candidate = prefix_conflict(glyphs, locations, moves)
        assert candidate == direct_conflict(rebuilt, deck, h)
        if candidate is not None:
            failure.append(candidate)
    return min(failure, key=lambda value: value[0], default=None)


def check_prune(base, direct_base):
    root = base.index(START_GLYPH)
    assert root == WIDTH + 25 and direct_base[root] == START_GLYPH
    admitted = set()
    for left, right in combinations(range(J + 1), 2):
        candidate = switched(direct_base, left, right)
        if candidate.index(START_GLYPH) in READABLE:
            admitted.add((left, right))
    forced = {tuple(sorted((root, target))) for target in READABLE}
    assert admitted == forced
    nominal = 1 + comb(J + 1, 2)
    return root, nominal - len(admitted)


def sweep(ciphertext, physical, chart):
    screened = {}
    witness_card_counts = Counter()
    for keyword in KEYWORDS:
        base = reset(keyword, chart)
        direct_base = replay.reset(keyword, ALPHABET, chart)
        assert list(base) == direct_base
        root, pruned = check_prune(base, direct_base)
        for h in range(WIDTH):
            stop_clocks = Counter({0: pruned})
            moves = moves_for(h)
            for target in READABLE:
                deck = switched(base, root, target)
                failed = early_witness(ciphertext, physical, deck, h, moves)
                if failed is None:
                    stop_clocks["compatible"] += 1
                else:
                    assert failed[0] > 0
                    stop_clocks[failed[0]] += 1
                    witness_card_counts[failed[1]] += 1
            assert sum(stop_clocks.values()) == 1 + comb(J + 1, 2)
            family = "original_h" if h in ORIGINAL_H else "other_h"
            screened.setdefault(family, Counter()).update(stop_clocks)
    return screened, witness_card_counts


def main():
    assert "## Follow-up — Certify the canonical opening" in NOTE.read_text(encoding="utf-8")
    started = utc()
    start = perf_counter()
    positives = controls()
    csv_raw, physical_raw = replay.read_physical(CSV_PATH, JSON_PATH)
    chart = tuple(sorted(set().union(*(raw[1:] for raw in csv_raw))))
    ciphertext = [raw[1:FIXED_START + 1] for raw in csv_raw]
    physical = [raw[1:FIXED_START + 1] for raw in physical_raw]
    assert all(body[0] == START_GLYPH and len(body) == FIXED_START for body in ciphertext)
    stop_counts, witness_cards = sweep(ciphertext, physical, chart)
    write_json(RESULTS / "one_swap.json", {
        "utc_start": started, "utc_end": utc(), "wall_seconds": perf_counter() - start,
        "controls": positives, "opening_width": FIXED_START,
        "nominal_cells": sum(sum(counts.values()) for counts in stop_counts.values()),
        "first_stop_clocks": stop_counts,
        "post_clock_zero_witness_glyph_counts": witness_cards,
    })
    print(stop_counts)


if __name__ == "__main__":
    main()
