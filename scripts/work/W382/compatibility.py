"""Census exact stationary-homophone fits in the two widened menus."""

import argparse
import json
import random
from bisect import bisect_left, bisect_right
from collections import Counter
from time import perf_counter

from markers import STRATA, dense_fragments, exact_candidate, fragments
from pupil import eye_fragments
from run import ORDER, load_inputs, write_receipt
from screen import FIRST, SECOND, register, rename_clauses, shuffle_clauses
from wordbreak import FIRST_LAYOUT, SECOND_LAYOUT, dense_builder

SEEDS = (382221501, 382221502, 382221504)
DRAWS = 199


def chart(text, glyphs):
    bindings = {}
    for c, g in zip(text, glyphs):
        if bindings.setdefault(g, c) != c:
            return None
    return bindings


def new_counts():
    return {stratum: 0 for stratum in STRATA}


def bitset_pairs(first, second, left, right, keep=False):
    by_glyph, by_equation = {}, {}
    stops = [a.stop for a in left]
    left_counts, right_counts = [0, 0], [0, 0]
    left_legal = [0, 0]
    for i, a in enumerate(left):
        train = chart(first, a.glyphs)
        if train is None:
            continue
        bit = 1 << i
        marker = bool(a.cut)
        left_counts[marker] += 1
        left_legal[marker] |= bit
        for glyph, letter in train.items():
            by_glyph[glyph] = by_glyph.get(glyph, 0) | bit
            pair = (glyph, letter)
            by_equation[pair] = by_equation.get(pair, 0) | bit
    eligible = left_legal[0] | left_legal[1]
    all_fits = set()
    counts = new_counts()
    for k, b in enumerate(right):
        held = chart(second, b.glyphs)
        if held is None:
            continue
        marker = bool(b.cut)
        right_counts[marker] += 1
        compatible = eligible & ((1 << bisect_right(stops, b.start)) - 1)
        for glyph, letter in held.items():
            forbidden = by_glyph.get(glyph, 0) & ~by_equation.get((glyph, letter), 0)
            compatible &= ~forbidden
            if not compatible:
                break
        for left_marker, mask in enumerate(left_legal):
            bits = mask & compatible
            counts[bool(left_marker), marker] += bin(bits).count("1")
        if keep:
            while compatible:
                bit = compatible & -compatible
                all_fits.add((bit.bit_length() - 1, k))
                compatible ^= bit
    return (left_counts, right_counts, counts), all_fits


def individually_legal(text, glyphs):
    return len(set(glyphs)) == len(set(zip(text, glyphs)))


def dense_pairs(first, second, body, first_builder, second_builder, left, right, keep=False):
    left_counts, right_counts = [0, 0], [0, 0]
    counts = new_counts()
    found = set()
    l_index, r_index = ({x: i for i, x in enumerate(rows)} for rows in (left, right))
    for mb in (False, True):
        held = [b for b in second_builder(body, len(second), mb) if individually_legal(second, b.glyphs)]
        right_counts[mb] = len(held)
        starts = [b.start for b in held]
        columns = [bytes(b.glyphs[i] for b in held) for i in range(len(second))]
        for ma in (False, True):
            train = [a for a in first_builder(body, len(first), ma) if individually_legal(first, a.glyphs)]
            left_counts[ma] = len(train)
            for a in train:
                start = bisect_left(starts, a.stop)
                if start == len(held):
                    continue
                tables = {c: bytearray(256) for c in set(second)}
                for c, table in tables.items():
                    for expected, glyph in zip(first, a.glyphs):
                        table[glyph] = int(expected != c)
                conflicts = 0
                for c, column in zip(second, columns):
                    conflicts |= int.from_bytes(column.translate(tables[c]), "little")
                suffix = conflicts.to_bytes(len(held), "little")[start:]
                counts[ma, mb] += suffix.count(0)
                if keep:
                    found.update((l_index[a], r_index[held[start + j]])
                                 for j, conflict in enumerate(suffix) if not conflict)
    return (left_counts, right_counts, counts), found


def brute_tiny():
    rng = random.Random(SEEDS[2])
    examples = Counter()
    for _ in range(64):
        first = "".join(rng.choices("ABCD", k=rng.randrange(2, 6)))
        second = "".join(rng.choices("ABCD", k=rng.randrange(2, 7)))
        carrier = tuple(rng.choices(range(6), k=rng.randrange(7, 18)))
        left, right = tuple(fragments(carrier, len(first))), tuple(fragments(carrier, len(second)))
        stats, observed = bitset_pairs(first, second, left, right, keep=True)
        dense = dense_pairs(first, second, carrier, dense_fragments, dense_fragments, left, right, keep=True)
        assert dense == (stats, observed)
        intended = set()
        for i, a in enumerate(left):
            for k, b in enumerate(right):
                if a.stop > b.start:
                    continue
                s, g = first + second, a.glyphs + b.glyphs
                legal = all(g[x] != g[y] or s[x] == s[y] for x in range(len(s)) for y in range(x))
                l = individually_legal(first, a.glyphs)
                r = individually_legal(second, b.glyphs)
                examples[l, r, legal] += 1
                if legal:
                    intended.add((i, k))
        assert observed == intended
    assert all(examples[key] for key in ((False, True, False), (True, False, False),
                                        (True, True, False), (True, True, True)))
    return sorted(examples.items())


def evaluate(first, second, data, csv_bodies, builders, class_at, audit_dense=False, keep=False):
    exact_count = 0
    by_panel = []
    best = []
    best_support = -1
    for panel in ORDER:
        left, right = data[panel]
        stats, matches = bitset_pairs(first, second, left, right, keep)
        if audit_dense:
            assert (stats, matches) == dense_pairs(first, second, csv_bodies[panel], *builders, left, right, keep)
        l_count, r_count, counts = stats
        exact_count += sum(counts.values())
        if keep:
            hist = Counter()
            for a_i, b_i in sorted(matches):
                a, b = left[a_i], right[b_i]
                trial = exact_candidate(first, second, a, b, csv_bodies[panel], ())
                assert not trial["clash"]
                support = trial["correct"]
                hist[support] += 1
                if support < best_support:
                    continue
                if support > best_support:
                    best = []
                    best_support = support
                registration = class_at.get((panel, a.start), "unregistered")
                references = ((other, option) for other in ORDER if other != panel for option in data[other][0]
                              if class_at.get((other, option.start), "unregistered") == registration)
                verified = exact_candidate(first, second, a, b, csv_bodies[panel], references)
                best.append({"panel": panel, "result": verified})
            assert sum(hist.values()) == sum(counts.values())
            by_panel.append({"panel": panel, "legal_left": l_count, "legal_right": r_count,
                             "counts": sorted(counts.items()), "prediction_histogram": sorted(hist.items())})
    return exact_count, by_panel, best


def controls(transform, seed, data, csv_bodies, builders, class_at, observed):
    rng = random.Random(seed)
    distribution = Counter()
    for draw in range(DRAWS):
        a, b = transform(rng, FIRST, SECOND)
        exact, _, _ = evaluate(a, b, data, csv_bodies, builders, class_at, audit_dense=draw < 2)
        distribution[exact] += 1
    return {"draws": DRAWS, "seed": seed, "distribution": sorted(distribution.items()),
            "tail": [1 + sum(n for exact, n in distribution.items() if exact >= observed), 1 + DRAWS]}


def main(name, started_utc):
    start = perf_counter()
    tiny = brute_tiny()
    hashes = {}
    atlas, physical, csv_bodies, _ = load_inputs(hashes)
    registered = register(ORDER, atlas)
    class_at = {(site.panel, site.start): site.start_class for site in registered}
    data = {panel: eye_fragments(name, body) for panel, body in physical.items()}
    builders = ((dense_fragments, dense_fragments) if name == "markers" else
                (dense_builder(FIRST_LAYOUT), dense_builder(SECOND_LAYOUT)))
    observed, panels, best = evaluate(FIRST, SECOND, data, csv_bodies, builders, class_at, True, True)
    print(json.dumps({"name": name, "exact": observed,
                      "best": max((row["result"]["correct"] for row in best), default=-1),
                      "elapsed": perf_counter() - start}), flush=True)
    nulls = {kind: controls(transform, seed, data, csv_bodies, builders, class_at, observed)
             for kind, transform, seed in zip(("identity", "positions"), (rename_clauses, shuffle_clauses), SEEDS)}
    receipt = {"model": name, "started_utc": started_utc, "sha256": hashes, "exact": observed,
               "panels": panels, "best": best, "tiny": tiny, "nulls": nulls, "seconds": perf_counter() - start}
    write_receipt(f"{name}_compatibility.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"panels", "best"}}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=("markers", "wordbreak"))
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    args = parser.parse_args()
    main(args.model, args.started_utc)
