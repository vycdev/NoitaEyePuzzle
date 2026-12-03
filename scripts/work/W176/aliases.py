"""W176 follow-up C: exact transfer power under two legal alias-use policies."""

import itertools
import json
import math
import random
import time
from collections import Counter
from fractions import Fraction

from scripts.work.W176 import replay, screen


THRESHOLD = 3


def masks_for_letter(word, letter, width):
    states = {(0, -1): 1}
    for symbol in word:
        steps = Counter()
        for (used, previous), count in states.items():
            if symbol == letter:
                for alias in range(width):
                    if alias != previous:
                        steps[used | (1 << alias), alias] += count
            else:
                steps[used, -1] += count
        states = steps
    counts = Counter()
    for (used, _), count in states.items():
        counts[used] += count
    return counts


def overlap_scores(head, named, unnamed):
    return min(THRESHOLD, len(head & named)), min(THRESHOLD, len(head & unnamed))


def outcomes(phrases, letter, width):
    banks = [masks_for_letter(word, letter, width) for word in phrases]
    possibilities = Counter()
    for ((h, hc), (n, nc), (u, uc)) in itertools.product(*(bank.items() for bank in banks)):
        scores = tuple(min(THRESHOLD, bin(h & mask).count("1")) for mask in (n, u))
        possibilities[scores] += hc * nc * uc
    return possibilities


def distribution(phrases, alphabet, short_required):
    # Each letter has two possible pool widths. A common per-letter denominator
    # makes the mixture over equal-weight pool assignments exact in integers.
    dp = {(0, 0, 0): 1}
    denominator = 1
    for letter in alphabet:
        branches = [outcomes(phrases, letter, width) for width in (2, 3)]
        totals = [sum(counts.values()) for counts in branches]
        scale = math.lcm(*totals)
        next_dp = Counter()
        for (short, left, right), prior in dp.items():
            for counts, total, is_short in zip(branches, totals, (1, 0)):
                next_short = short + is_short
                if next_short > short_required:
                    continue
                multiplier = scale // total
                for (a, b), count in counts.items():
                    state = next_short, min(THRESHOLD, left + a), min(THRESHOLD, right + b)
                    next_dp[state] += prior * count * multiplier
        denominator *= scale
        dp = next_dp
    denominator *= math.comb(len(alphabet), short_required)
    probabilities = {
        (left, right): Fraction(weight, denominator)
        for (short, left, right), weight in dp.items() if short == short_required
    }
    assert sum(probabilities.values()) == 1
    return probabilities


def independent_small():
    phrases = ("ABBA", "BAAA", "AABB")
    combined = Counter()
    paths_checked = []
    for short in "AB":
        widths = {letter: 2 if letter == short else 3 for letter in "AB"}
        aliases = {letter: [f"{letter}{i}" for i in range(width)] for letter, width in widths.items()}
        histograms = []
        for text in phrases:
            ordered_paths = itertools.product(*(aliases[letter] for letter in text))
            seen = Counter(frozenset(path) for path in ordered_paths
                           if all(a != b for a, b in zip(path, path[1:])))
            histograms.append(seen)
        masses = [sum(row.values()) for row in histograms]
        scale = 2 * math.prod(masses)
        paths_checked.append(math.prod(masses))
        for ((h, hc), (n, nc), (u, uc)) in itertools.product(*(row.items() for row in histograms)):
            combined[overlap_scores(h, n, u)] += Fraction(hc * nc * uc, scale)
    assert combined == distribution(phrases, "AB", 1)
    return paths_checked


def new_restricted_chart(cribs):
    head, named, unnamed = screen.clips(cribs)
    doubles = {word[i] for word in (*named, unnamed) for i in screen.adjacent_repeats(word)}
    head_letters = set(head)
    short = [letter for letter in screen.ALPHABET if letter not in doubles & head_letters][:4]
    pools = {}
    cursor = 0
    for letter in screen.ALPHABET:
        width = 2 if letter in short else 3
        pools[letter] = tuple(range(cursor, cursor + width))
        cursor += width
    assert cursor == 83 and not screen.adjacent_repeats(head)
    return pools, short


def restricted_witnesses(cribs, lines):
    pools, short = new_restricted_chart(cribs)
    key = {glyph: letter for letter, glyphs in pools.items() for glyph in glyphs}
    rng = random.Random(1760083)
    checks = []
    for number in range(8):
        named, un = screen.PAIRS[number % 6]
        layout = (5, 24, named, un, number, 2)
        for attempt in range(1, 65):
            template = screen.plant_bodies(cribs, layout, pools, rng, 3)
            bodies = [list(body) for body in template]
            head = set("".join(cribs.head))
            for role, (panel, start, text) in enumerate(screen.spans(bodies, cribs, layout)):
                sequence = []
                for letter in text:
                    options = pools[letter]
                    if role == 0:
                        options = options[:1]
                    elif letter in head:
                        options = options[1:]
                    sequence.append(rng.choice([g for g in options if not sequence or sequence[-1] != g]))
                body = bodies[panel]
                end = start + len(sequence)
                body[start:end] = sequence
                if body[start - 1] == body[start]:
                    forbidden = {body[start - 2], body[start]}
                    body[start - 1] = rng.choice([glyph for glyph in key if glyph not in forbidden])
                if body[end - 1] == body[end]:
                    forbidden = {body[end - 1], body[end + 1]}
                    body[end] = rng.choice([glyph for glyph in key if glyph not in forbidden])
            if set(itertools.chain.from_iterable(bodies)) == key.keys():
                break
        else:
            raise RuntimeError(f"restricted aliases for named line {number + 1} exhausted inventory redraws")
        screen.validate_geometry(bodies)
        report = screen.evaluate(bodies, cribs)[3]
        assert dict(report["exact"])[layout] == (0, 0)
        pairs = replay.physical_clip_pairs(bodies, lines, layout)
        assert replay.closure(pairs, 3)
        for text, glyphs in pairs:
            assert "".join(key[glyph] for glyph in glyphs) == text
        assert not set(pairs[0][1]) & (set(pairs[1][1]) | set(pairs[2][1]))
        independent = replay.oracle(bodies, lines)[3]
        assert independent["exact"][layout] == (0, 0)
        assert len(independent["exact"]) == len(report["exact"])
        checks.append({
            "line": number + 1, "layout": layout, "redraws": attempt - 1,
            "true_role_scores": [0, 0], "compatible_placements": len(report["exact"]),
            "menu_floor_placements": sum(min(scores) >= 3 for _, scores in report["exact"]),
            "literal_sequences": [glyphs for _, glyphs in pairs],
        })
    return short, checks


def rational(fraction):
    return {"numerator": fraction.numerator, "denominator": fraction.denominator,
            "decimal": float(fraction)}


def main():
    start = screen.utc()
    began = time.perf_counter()
    _, cribs = screen.read_source()
    lines = replay.source_lines()
    tiny = independent_small()
    short, witnesses = restricted_witnesses(cribs, lines)
    head, named, unnamed = screen.clips(cribs)
    arms = []
    for role, line in enumerate(named, 1):
        probabilities = distribution((head, line, unnamed), screen.ALPHABET, 4)
        summaries = {
            "both_pass": probabilities.get((3, 3), Fraction(0)),
            "named_pass": sum(v for (a, _), v in probabilities.items() if a == 3),
            "unnamed_pass": sum(v for (_, b), v in probabilities.items() if b == 3),
        }
        arms.append({
            "line": role, "summary": {name: rational(p) for name, p in summaries.items()},
            "joint_law": {f"{a},{b}": rational(p) for (a, b), p in sorted(probabilities.items())},
        })
    receipt = {
        "start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
        "exhaustive_tiny_paths_by_short_letter": tiny, "local_uniform_alias_law": arms,
        "restricted_short_pools": short, "restricted_witnesses": witnesses,
    }
    screen.firm_write(screen.RESULTS / "ALIASES.json", receipt)
    print(json.dumps({"both_pass": [arm["summary"]["both_pass"]["decimal"] for arm in arms],
                      "restricted_witnesses": len(witnesses), "wall_seconds": receipt["wall_seconds"]}))


if __name__ == "__main__":
    main()
