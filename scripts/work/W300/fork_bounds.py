"""Minimum changed cells for same-mixer, same-clock opening forks."""

import json
import random
import time
from collections import Counter
from itertools import combinations, product

import mean_bijection as mb
import mean_screen as screen
import replay
import trial as literal
from trial import ALL_A, EAST_WEST, PANELS, PITCHES, RESULTS, SEED, inverse, matrix, multiply

PRIME = 83
WIDTH = 5
NNULL = 99
PLANT_SEED = SEED + 327680
NULL_SEED = SEED + 393216


def differences(left, right):
    return tuple((b - a) % PRIME for a, b in zip(left, right))


def center(values):
    mean = screen.mean(values)
    return tuple((value - mean) % PRIME for value in values)


def forks(raw, ranks, starts, origin):
    unique = {}
    skipped = 0
    compared = 0
    for left, right in combinations(range(len(PANELS)), 2):
        if starts[left] != starts[right]:
            continue
        compared += 1
        left_body, right_body = raw[left][1:], raw[right][1:]
        common = min(len(left_body), len(right_body))
        for first in range(origin, common - WIDTH + 1, WIDTH):
            a, b = left_body[first:first + WIDTH], right_body[first:first + WIDTH]
            if a != b:
                phase = starts[left] ^ ((first - origin) // WIDTH % 2)
                key = (phase, *sorted((tuple(ranks[value] for value in a), tuple(ranks[value] for value in b))))
                unique.setdefault(key, []).append((left, right, first))
                break
        else:
            skipped += 1
    return list(unique.items()), compared, skipped


def unchanged_after_mean_change(relative_plain, cipher_delta):
    if sum(cipher_delta) % PRIME == 0:
        return relative_plain.count(0)
    counts = Counter(relative_plain)
    counts.pop(0, None)
    return max(counts.values(), default=0)


def lower_bound(phase, cipher_delta, transpose, diagonal):
    operator = inverse(mb.quotient(phase, WIDTH, transpose, diagonal))
    if operator is None:
        return None
    diff = differences((cipher_delta[0],) * WIDTH, cipher_delta)[1:]
    projected = mb.centered(operator, diff, pow(WIDTH, -1, PRIME))
    return WIDTH - unchanged_after_mean_change(projected, cipher_delta)


def exact_literal(phase, cipher_delta, transpose, diagonal):
    operator = inverse(matrix(PITCHES[phase], WIDTH, transpose, diagonal))
    if operator is None:
        return None
    return sum(value != 0 for value in multiply(operator, cipher_delta))


def independent_bound(phase, delta, transpose, diagonal):
    operator = mb.quotient_inverse_independent(phase, WIDTH, transpose, diagonal)
    if operator is None:
        return None
    relative_delta = tuple((value - delta[0]) % PRIME for value in delta[1:])
    projected = mb.centered(operator, relative_delta, pow(WIDTH, -1, PRIME))
    uniform_only = sum(delta) % PRIME == 0
    permitted = (0,) if uniform_only else range(1, PRIME)
    minimum = WIDTH + 1
    for shift in permitted:
        change = tuple((value + shift) % PRIME for value in projected)
        forward = replay.convolve(change, replay.SOURCE_PITCHES[phase], transpose, diagonal)
        assert center(forward) == center(delta)
        minimum = min(minimum, sum(value != 0 for value in change))
    return minimum


def verify_literal(phase, delta, transpose, diagonal):
    operator = mb.quotient_inverse_independent(phase, WIDTH, transpose, diagonal)
    differences_ct = tuple((value - delta[0]) % PRIME for value in delta[1:])
    projected = mb.centered(operator, differences_ct, pow(WIDTH, -1, PRIME))
    gain = (sum(replay.SOURCE_PITCHES[phase]) + diagonal) % PRIME
    center_delta = screen.mean(delta) * pow(gain, -1, PRIME) % PRIME
    plain = tuple((value + center_delta) % PRIME for value in projected)
    assert replay.convolve(plain, replay.SOURCE_PITCHES[phase], transpose, diagonal) == delta
    return sum(value != 0 for value in plain)


def verify_coordinates(case, reference, chart):
    (phase, a, b), anchors = case
    for left, right, first in anchors:
        glyph_blocks = []
        for panel in (left, right):
            physical, cells, _ = reference[panel]
            glyphs = []
            for triangle in cells[first + 1:first + 1 + WIDTH]:
                digits = tuple(physical[row][column] for row, column in triangle["coordinates"])
                glyphs.append(25 * digits[0] + 5 * digits[1] + digits[2])
            glyph_blocks.append(tuple(glyphs))
        assert sorted(glyph_blocks) == sorted(tuple(chart[rank] for rank in block) for block in (a, b))


def positive_controls():
    rng = random.Random(PLANT_SEED)
    precise = 0
    preserved_means = 0
    for phase, transpose, edit_count, draw in product(range(2), (False, True), (1, 2), range(10)):
        plain_left = tuple(rng.randrange(PRIME) for _ in range(WIDTH))
        locations = rng.sample(range(WIDTH), edit_count)
        increments = [rng.randrange(1, PRIME) for _ in locations]
        if edit_count == 2:
            increments[1] = -increments[0] if draw % 2 == 0 else (1 - increments[0]) % PRIME
            if not increments[1]:
                increments[1] = 1
        changes = dict(zip(locations, increments))
        plain_right = tuple((value + changes.get(index, 0)) % PRIME for index, value in enumerate(plain_left))
        assert sum(a != b for a, b in zip(plain_left, plain_right)) == edit_count
        diagonal = rng.randrange(PRIME)

        def cubic_block(plain):
            base = replay.convolve(plain, replay.SOURCE_PITCHES[phase], transpose, diagonal)
            source_mean = screen.mean(plain)
            adjustment = (source_mean ** 3 + 19 - screen.mean(base)) % PRIME
            return tuple((value + adjustment) % PRIME for value in base)

        delta = differences(cubic_block(plain_left), cubic_block(plain_right))
        assert any(delta)
        preserved_means += sum(delta) % PRIME == 0
        bound = lower_bound(phase, delta, transpose, diagonal)
        assert bound == independent_bound(phase, delta, transpose, diagonal)
        assert 1 <= bound <= edit_count
        precise += bound == edit_count

        fixed_left = replay.convolve(plain_left, replay.SOURCE_PITCHES[phase], transpose, 0)
        fixed_right = replay.convolve(plain_right, replay.SOURCE_PITCHES[phase], transpose, 0)
        assert exact_literal(phase, differences(fixed_left, fixed_right), transpose, 0) == edit_count
    assert preserved_means == 20
    assert lower_bound(0, (7,) * WIDTH, False, 0) == WIDTH
    return precise, preserved_means


def scope_menu():
    return tuple((origin, name, starts) for origin, (name, starts) in product(
        (0, 1), (("allA", ALL_A), ("eastA-westB", EAST_WEST))))


def calculate(cases, transpose, diagonal, literal_only, audit):
    counts = [0] * WIDTH
    first_over_two = None
    for (phase, a, b), anchors in cases:
        delta = differences(a, b)
        if literal_only:
            minimum = exact_literal(phase, delta, transpose, diagonal)
            if audit:
                assert minimum == verify_literal(phase, delta, transpose, diagonal)
        else:
            minimum = lower_bound(phase, delta, transpose, diagonal)
            if audit:
                assert minimum == independent_bound(phase, delta, transpose, diagonal)
        assert minimum is not None
        counts[minimum - 1] += 1
        if minimum > 2 and first_over_two is None:
            left, right, first = anchors[0]
            first_over_two = [PANELS[left], PANELS[right], first, "AB"[phase], a, b, minimum]
    return counts, first_over_two


def shuffled_cases(cases, mapping):
    return [((phase, tuple(mapping[value] for value in a), tuple(mapping[value] for value in b)), anchors)
            for (phase, a, b), anchors in cases]


def main():
    start = time.monotonic()
    precise, means_preserved = positive_controls()
    print(f"80 sparse-edit plants passed; {precise} exact lower bounds.", flush=True)
    raw, reference, chart = literal.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    fixed = ranks[66]
    scopes = []
    null_counts = {"literal": [[0, 0] for _ in range(NNULL)], "free_mean": [[0, 0] for _ in range(NNULL)]}
    rng = random.Random(NULL_SEED)
    mappings = []
    for _ in range(NNULL):
        others = [rank for rank in range(PRIME) if rank != fixed]
        rng.shuffle(others)
        others.insert(fixed, fixed)
        assert len(set(others)) == PRIME and others[fixed] == fixed
        mappings.append(others)
    for origin, label, starts in scope_menu():
        cases, compared, skipped = forks(raw, ranks, starts, origin)
        assert cases and skipped == 0
        for case in cases:
            verify_coordinates(case, reference, chart)
        scope = {"origin": origin, "schedule": label, "comparable_pairs": compared,
                 "tested_pairs": len(cases), "pairs_without_full_fork": skipped,
                 "anchors": [[[PANELS[left], PANELS[right], first] for left, right, first in records]
                             for _, records in cases], "settings": []}
        shuffled = [shuffled_cases(cases, mapping) for mapping in mappings]
        for transpose, (kind, diagonals) in product((False, True), (("literal", (0, 1)), ("free_mean", range(PRIME)))):
            for diagonal in diagonals:
                use_literal = kind == "literal"
                counts, witness = calculate(cases, transpose, diagonal, use_literal, audit=True)
                passes_null = [0, 0]
                for draw, cohort in enumerate(shuffled):
                    null_histogram, _ = calculate(cohort, transpose, diagonal, use_literal, audit=False)
                    for index, threshold in enumerate((1, 2)):
                        if sum(null_histogram[:threshold]) == len(cases):
                            passes_null[index] += 1
                            null_counts[kind][draw][index] += 1
                scope["settings"].append({"transpose": transpose, "diagonal": diagonal,
                                          "kind": kind, "distance_histogram": counts,
                                          "witness_over_two": witness, "null_pass_counts": passes_null})
        print(f"Origin {origin} {label}: {compared} comparable pairs, {len(cases)} distinct fork blocks.", flush=True)
        scopes.append(scope)
    receipt = {"regenerate": "python3 -B scripts/work/W300/fork_bounds.py",
               "script_seconds": time.monotonic() - start,
               "plants": {"count": 80, "tight_bounds": precise, "equal_means": means_preserved},
               "null_seed": NULL_SEED, "null_draws": NNULL,
               "scopes": scopes, "null_totals": null_counts}
    (RESULTS / "forks.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Fork lower bounds complete in {receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
