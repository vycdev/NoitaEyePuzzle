#!/usr/bin/env python3
"""Certify unavoidable equal-glyph conflicts for W345's supplied cribs."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
import json
import random
from time import perf_counter

import replay
import screen

POLICIES = ("shared", "side", "panel", "span")


def domain(policy, span):
    if policy == "shared":
        return "*"
    if policy == "side":
        return span.panel[:-1]
    if policy == "panel":
        return span.panel
    assert policy == "span"
    return span.panel, span.role


def events(panels, layout):
    return [(span, offset, letter, symbol)
            for span in layout
            for offset, (letter, symbol) in enumerate(zip(span.text, screen.glyphs(panels, span)))]


def modal_cost(aligned, policy):
    counts = defaultdict(Counter)
    for span, _, letter, symbol in aligned:
        counts[(domain(policy, span), symbol)][letter] += 1
    return sum(sum(bucket.values()) - max(bucket.values()) for bucket in counts.values())


def cover_size(letters):
    n = len(letters)
    if n < 2:
        return 0
    # In the conflict graph each equal-glyph pair with unequal letters is an edge.
    neighbors = tuple(sum(1 << j for j in range(n) if letters[i] != letters[j]) for i in range(n))

    @lru_cache(maxsize=None)
    def cover(mask):
        for i, adjacent in enumerate(neighbors):
            if mask & (1 << i) and mask & adjacent:
                j_bit = (mask & adjacent) & -(mask & adjacent)
                return 1 + min(cover(mask ^ (1 << i)), cover(mask ^ j_bit))
        return 0

    return cover((1 << n) - 1)


def independent_cost(aligned, policy):
    groups = defaultdict(list)
    for span, _, letter, symbol in aligned:
        if policy == "shared":
            key = symbol
        elif policy == "side":
            # Compare the first character, which uniquely identifies East and West.
            key = (symbol, span.panel[0])
        elif policy == "panel":
            key = (symbol, span.panel)
        else:
            assert policy == "span"
            key = (symbol, span.panel, span.start)
        groups[key].append(letter)
    return sum(map(cover_size, groups.values()))


def brute_cost(text, tape):
    for kept in range(len(text), -1, -1):
        for positions in combinations(range(len(text)), kept):
            if all(tape[i] != tape[j] or text[i] == text[j] for i, j in combinations(positions, 2)):
                return len(text) - kept
    raise AssertionError("The empty set is always legal")


def tiny_tests():
    checked = 0
    span = screen.Span("east1", "train", 1, ())
    for length in range(6):
        tapes = tuple(product(range(2), repeat=length))
        for text, tape in product(tapes, repeat=2):
            aligned = [(span, i, letter, symbol) for i, (letter, symbol) in enumerate(zip(text, tape))]
            expected = brute_cost(text, tape)
            assert modal_cost(aligned, "shared") == independent_cost(aligned, "shared") == expected
            checked += 1
    return checked


def menu_costs(panels, words, verify=False):
    for arm, assignment, placement in screen.MENU:
        normalized = screen.normal_form(words, arm)
        layout = screen.spans(panels, normalized, assignment, placement)
        aligned = events(panels, layout)
        if verify:
            costs = {policy: modal_cost(aligned, policy) for policy in POLICIES}
            assert costs == {policy: independent_cost(aligned, policy) for policy in POLICIES}
            heads = [event for event in aligned if event[0].role == "train"]
            head_cost = modal_cost(heads, "shared")
            assert head_cost == independent_cost(heads, "shared")
            yield {"setting": (arm, assignment, placement), **costs, "training_only": head_cost}
        else:
            yield modal_cost(aligned, "shared")


def nulls(words):
    rng = random.Random(20261205345101)
    east, west = words[0], words[2]
    adjective_equal = [i for i, (a, b) in enumerate(zip(east[1], west[1])) if a == b]
    adjective_unequal = [i for i, (a, b) in enumerate(zip(east[1], west[1])) if a != b]
    unequal = set(adjective_unequal)
    accepted = attempted = 0
    while accepted < screen.N_SHUFFLES:
        attempted += 1
        noun = "".join(rng.sample(east[0], len(east[0])))
        terminal = "".join(rng.sample(east[2], len(east[2])))
        order = list(range(len(east[1])))
        for block in (adjective_equal, adjective_unequal):
            for target, source in zip(block, rng.sample(block, len(block))):
                order[target] = source
        ea = "".join(east[1][i] for i in order)
        wa = "".join(west[1][i] for i in order)
        if any(a == b for word in (noun, ea, wa, terminal) for a, b in zip(word, word[1:])):
            continue
        assert {i for i, (a, b) in enumerate(zip(ea, wa)) if a != b} == unequal
        for line, original in (((noun, ea, terminal), east), ((noun, wa, terminal), west)):
            assert all(Counter(mixed) == Counter(fixed) for mixed, fixed in zip(line, original))
        accepted += 1
        yield ((noun, ea, terminal), words[1], (noun, wa, terminal), words[3]), attempted


def physical_certificate(panels, raw, words):
    bodies = json.loads(raw)["messages"]
    texts = ["".join(words[i]) for i in (0, 2)]
    ta, tb = (panels[name].values for name in screen.NAMES[:2])
    first_glyph_fork = next(i for i, (x, y) in enumerate(zip(ta, tb)) if x != y)
    first_letter_fork = 1 + next(i for i, (a, b) in enumerate(zip(*texts)) if a != b)
    assert first_glyph_fork > first_letter_fork
    prefix = []
    collisions = []
    for i, (left_letter, right_letter) in enumerate(zip(*texts), 1):
        original_cells = []
        for name, tape in zip(screen.NAMES[:2], (ta, tb)):
            cell = bodies[name]["trigrams"][i + 1]
            rows = bodies[name]["rows"]
            coords = cell["coordinates"]
            digits = [rows[row][column] for row, column in coords]
            assert digits == cell["digits"]
            assert cell["index"] == i + 1 and int("".join(map(str, digits)), 5) == tape[i]
            original_cells.append({"panel": name, "stored_index": i + 1, "digits": digits,
                                   "coordinates": coords})
        if i <= first_letter_fork:
            assert ta[i] == tb[i]
            prefix.append(ta[i])
        if ta[i] == tb[i] and left_letter != right_letter:
            collisions.append({"body_index": i, "letters_earth_east": (left_letter, right_letter),
                               "glyph": ta[i], "physical": original_cells})
    return {"first_glyph_fork_body_index": first_glyph_fork,
            "first_letter_fork_body_index": first_letter_fork,
            "shared_glyphs_through_first_letter_fork": prefix, "collisions": collisions}


def run():
    t0, started = perf_counter(), screen.utc()
    tiny = tiny_tests()
    words, _ = screen.source_text(screen.SOURCE.read_bytes())
    shuffled = list(nulls(words))
    assert len(shuffled) == screen.N_SHUFFLES
    shuffled_words = [words for words, _ in shuffled]
    calibration = []
    for i in range(24):
        _, plant, _ = screen.plant(words, i)
        score = min(menu_costs(plant, words))
        null_scores = [min(menu_costs(plant, decoy)) for decoy in shuffled_words]
        assert score == 0
        calibration.append(1 + sum(null <= score for null in null_scores))

    physical = replay.PHYSICAL.read_bytes()
    csv_raw = screen.CSV.read_bytes()
    panels = screen.csv_panels(csv_raw)
    assert replay.physical_panels(physical, csv_raw) == {
        name: (panel.values, panel.row_starts) for name, panel in panels.items()
    }
    observed = list(menu_costs(panels, words, verify=True))
    observed_min = min(row["shared"] for row in observed)
    null_scores = [min(menu_costs(panels, decoy)) for decoy in shuffled_words]
    numerator = 1 + sum(null <= observed_min for null in null_scores)
    screen.write("obstructions.json", {
        "started_utc": started, "finished_utc": screen.utc(), "elapsed_seconds": perf_counter() - t0,
        "tiny_exact_checks": tiny, "eye": observed, "minimum_shared": observed_min,
        "head_conditioned_null_attempts": shuffled[-1][1],
        "head_conditioned_null_minima": null_scores, "lower_tail": [numerator, 400],
        "planted_tail_numerators": calibration,
        "common_reset_certificate": physical_certificate(panels, physical, words),
    })
    print(json.dumps({"eye": observed, "lower_tail": [numerator, 400],
                      "positive_numerators": Counter(calibration)}))


if __name__ == "__main__":
    run()
