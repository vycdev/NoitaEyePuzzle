"""Compare the pinned solver to literal enumeration of all small charts."""

import random
import time
from collections import Counter, defaultdict
from itertools import permutations, product

from fit import PinnedSystem
from literal import edit_menu, encrypt, literal_swap, matches, witness
from residue import value
from score_packets import audit_swap, view
from setup_w266 import CAPS, RESULTS, SEEDS, no_doubles, save, utc

ALPHABET = "AB"
LENGTH = 11
CENTER = 4
SITES = (0, 1)
WIDTH = 9


def decrypt(output, chart, inverse, coordinate, word):
    text = "".join(inverse[glyph] for glyph in output)
    return text if matches(text, coordinate, word) and encrypt(text, chart) == output else None


def by_chart(output, coordinate, word, all_charts, extend=0):
    possible = defaultdict(set)
    for i, (table, inverse) in enumerate(all_charts):
        plain = decrypt(output, table, inverse, coordinate, word)
        if plain is None:
            continue
        for tail in product(ALPHABET, repeat=extend):
            complete = plain + "".join(tail)
            if no_doubles(encrypt(complete, table)):
                possible[complete].add(i)
    return possible


def irreducible_edits(text):
    literal = list(edit_menu(text, ALPHABET, CENTER, SITES))
    lower = {candidate for edits, candidate in literal if len(edits) < 2}
    for edits, candidate in literal:
        if len(edits) == 2 and candidate in lower:
            continue
        yield tuple((at, kind) for at, kind, _ in edits), candidate


def brute(packet, all_charts):
    a, b, c = packet["registered"]
    at_a, at_b, at_c = packet["crib_cells"]
    word = packet["word"]
    first = by_chart(a, at_a, word, all_charts, LENGTH - len(a))
    second = by_chart(b, at_b, word, all_charts)
    two, three, swap = set(), set(), False
    checked = Counter()
    for intact, firsts in first.items():
        for script, variant in irreducible_edits(intact):
            checked["two_literal_edits"] += 1
            if len(variant) < len(b):
                continue
            seconds = second.get(variant[:len(b)], ())
            if any(j != i and no_doubles(encrypt(variant, all_charts[j][0]))
                   for i in firsts for j in seconds):
                two.add(script)
    pairs = literal_swap(a, b, c, at_b, at_c, word, CENTER, 3 * len(ALPHABET))
    for j, (table, inverse) in enumerate(all_charts):
        intact = decrypt(c, table, inverse, at_c, word)
        if intact is None or not any(i != j for i in first.get(intact, ())):
            continue
        if pairs and no_doubles(c):
            swap = True
        for script, variant in irreducible_edits(intact):
            checked["three_literal_edits"] += 1
            if len(variant) < len(b) or not matches(variant, at_b, word):
                continue
            output = encrypt(variant, table)
            if no_doubles(output) and output[:len(b)] == b:
                three.add(script)
    return two, three, swap, checked


def tiny_fixtures(all_charts, rng):
    for i in range(30):
        kind = ("substitution", "insertion", "deletion", "two", "clean", "swap", "donor")[i % 7]
        while True:
            text = "".join(rng.choices(ALPHABET, k=LENGTH))
            a_chart, shared = [chart for chart, _ in rng.sample(all_charts, 2)]
            clean = encrypt(text, shared)
            if not no_doubles(clean):
                continue
            width = (1, 2, 3)[i % 3]
            at = rng.randrange(CENTER - width + 1)
            word = text[at:at + width]
            fixed = set(clean[:CENTER])
            visible = set(clean[CENTER:WIDTH]) - fixed
            if kind == "swap":
                pairs = [(x, y) for x in range(6) for y in range(x + 1, 6)
                         if not ({x, y} & fixed) and ({x, y} & visible)]
                if not pairs:
                    continue
                x, y = rng.choice(pairs)
                b = [y if g == x else x if g == y else g for g in clean[:WIDTH]]
                c = clean
            elif kind == "donor":
                alternatives = ["".join(w) for w in product(ALPHABET, repeat=LENGTH - len(word))]
                alternatives = [v[:at] + word + v[at:] for v in alternatives]
                c_pool = [out for v in alternatives if v != text
                          for out in [encrypt(v, shared)] if no_doubles(out)]
                if not c_pool:
                    continue
                b, c = clean[:WIDTH], rng.choice(c_pool)
            else:
                eligible = [encrypt(variant, shared) for script, variant in irreducible_edits(text)
                            if (kind == "clean" and not script or kind == "two" and len(script) == 2
                                or len(script) == 1 and script[0][1] == kind)]
                eligible = [out for out in eligible if len(out) >= WIDTH and no_doubles(out)]
                if not eligible:
                    continue
                b, c = rng.choice(eligible)[:WIDTH], clean
            yield kind, {"registered": [encrypt(text, a_chart)[:WIDTH], b, c],
                         "offsets": [0, 0, 0], "crib_cells": [at] * 3,
                         "word": word, "alphabet": ALPHABET}
            break


def check_pinned_system(rng):
    for _ in range(200):
        n = rng.randrange(2, 7)
        equal = [rng.choices(range(3), k=n) for _ in range(rng.randrange(6))]
        unequal = [rng.choices(range(3), k=n) for _ in range(rng.randrange(6))]

        def encode(row):
            return tuple(sum(1 << i for i, val in enumerate(row) if val == level)
                         for level in (1, 2))

        system = PinnedSystem(n, (1 << (n - 1), 0), [encode(row) for row in equal],
                              [encode(row) for row in unequal], float("inf"))

        def dot(row, vector):
            return sum(x * y for x, y in zip(row, vector)) % 3

        expected = {vector for vector in product(range(3), repeat=n - 1)
                    if all(dot(row, (*vector, 1)) == 0 for row in equal)
                    and all(dot(row, (*vector, 1)) != 0 for row in unequal)}
        actual = {tuple(value((1 << i, 0), system.vector(j)) for i in range(n - 1))
                  for j in range(system.count)}
        assert actual == expected


def main():
    start, clock = utc(), time.perf_counter()
    named = [(ch, p) for ch in ALPHABET for p in range(3)]
    charts = [(dict(zip(named, glyphs)), dict(zip(glyphs, (ch for ch, _ in named))))
              for glyphs in permutations(range(len(named)))]
    rng = random.Random(SEEDS["tiny"])
    totals = Counter()
    by_arm = Counter()
    for i, (kind, packet) in enumerate(tiny_fixtures(charts, rng)):
        two, three, swap, checked = brute(packet, charts)
        for count, expected in ((2, two), (3, three)):
            rows = view(packet, f"tiny-{i}", count, length=LENGTH, center=CENTER, sites=SITES)
            assert all(row["status"] not in CAPS for row in rows), (i, rows)
            got = {row["script"] for row in rows if row["status"] == "viable"}
            assert got == expected, (i, kind, count, packet, got, expected)
            for row in rows:
                if row["status"] == "viable":
                    totals["replayed_cells"] += witness(packet, row["witness"], count,
                                                        LENGTH, CENTER, SITES)
            totals["script_checks"] += len(rows)
        alternative = audit_swap(packet, f"tiny-{i}", length=LENGTH, center=CENTER, sites=SITES)
        assert alternative["status"] not in CAPS
        assert (alternative["status"] == "viable") == swap, (i, packet, alternative, swap)
        if swap:
            totals["replayed_cells"] += witness(packet, alternative["witness"], 3,
                                                LENGTH, CENTER, SITES, alternative["pair"])
            totals["swap_witnesses"] += 1
        by_arm[kind] += 1
        totals["chart_pool_scans"] += 3 * len(charts)
        totals.update(checked)
    check_pinned_system(rng)
    receipt = {"fixtures": dict(by_arm), "totals": dict(totals), "pinned_systems": 200,
               "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "tiny.json", receipt)
    print(receipt)


if __name__ == "__main__":
    main()
