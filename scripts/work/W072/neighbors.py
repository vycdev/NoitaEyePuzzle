"""Exact homophonic candidate counts for the two neighboring W012 repeat doses."""

import hashlib
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from census import FALLING, cap_probability, positions_by_letter
from replay import audit_book
from screen import CAP, HERE, POP_COUNT, ROOT, WIDTHS, W012, book, digest, eligible

DOSES = ((25, 1), (26, 3))
EDGE_RADIX = 32


def edge_code(a, b):
    return EDGE_RADIX * a + b


def pattern_code(edges):
    result = 0
    for edge in sorted(edges):
        result = (result << 10) | edge
    return result


@lru_cache(maxsize=16384)
def letter_options(sites, excess):
    """Build legal restricted-growth partitions over one letter's occurrences."""
    options = []
    first_sites = []
    repeated = []

    def visit(i, previous_group):
        if i == len(sites):
            options.append((len(repeated), tuple(repeated), FALLING[len(first_sites)]))
            return
        site = sites[i]
        adjacent = i > 0 and site == sites[i - 1] + 1
        if len(repeated) < excess:
            for group, first in enumerate(first_sites):
                if not adjacent or group != previous_group:
                    repeated.append(edge_code(first, site))
                    visit(i + 1, group)
                    repeated.pop()
        if len(first_sites) < 3:
            first_sites.append(site)
            visit(i + 1, len(first_sites) - 1)
            first_sites.pop()

    visit(0, -1)
    return tuple(options)


def source_patterns(text, excess):
    coordinates = positions_by_letter(text)
    if sum(max(0, len(sites) - 3) for sites in coordinates.values()) > excess:
        return
    groups = []
    singleton_weight = 1
    for sites in coordinates.values():
        if len(sites) == 1:
            singleton_weight *= 3
        else:
            options = letter_options(tuple(sites), excess)
            if not options:
                return
            groups.append(options)
    minimum_excess = [0] * (len(groups) + 1)
    maximum_excess = [0] * (len(groups) + 1)
    for i in range(len(groups) - 1, -1, -1):
        possible = [n for n, _, _ in groups[i]]
        minimum_excess[i] = minimum_excess[i + 1] + min(possible)
        maximum_excess[i] = maximum_excess[i + 1] + max(possible)

    def visit(index, remaining, edges, weight):
        if not minimum_excess[index] <= remaining <= maximum_excess[index]:
            return
        if index == len(groups):
            yield pattern_code(edges), weight
            return
        for excess_here, repeats, assignments in groups[index]:
            yield from visit(index + 1, remaining - excess_here, edges + repeats, weight * assignments)

    yield from visit(0, excess, (), singleton_weight)


def independent_weight(text, excess):
    """Count all proper tag colorings at the dose by an occupancy convolution."""
    states = [1] + [0] * excess
    for positions in positions_by_letter(text).values():
        size = len(positions)
        joined = sum(b == a + 1 for a, b in zip(positions, positions[1:]))
        components = size - joined
        updated = [0] * (excess + 1)
        for k in range(1, min(size, 3) + 1):
            lost = size - k
            if lost > excess:
                continue
            onto = 0
            for choice in range(1, k + 1):
                onto += (
                    (-1) ** (k - choice) * math.comb(k, choice)
                    * choice ** components * (choice - 1) ** joined
                )
            assignments = math.comb(3, k) * onto
            for j in range(excess + 1 - lost):
                updated[j + lost] += assignments * states[j]
        states = updated
        if not any(states):
            return 0
    return states[-1]


def pairings(items):
    if not items:
        yield ()
        return
    first = items[0]
    for i, second in enumerate(items[1:], 1):
        rest = items[1:i] + items[i + 1:]
        for tail in pairings(rest):
            yield ((first, second),) + tail


SIX_PAIRINGS = tuple(pairings(tuple(range(6))))


def universe(width, excess):
    sites = range(width)
    if excess == 1:
        for i, j in itertools.combinations(sites, 2):
            if j - i > 1:
                yield "pair", (edge_code(i, j),)
        return
    assert excess == 3
    for a, b, c, d in itertools.combinations(sites, 4):
        if b - a > 1 and c - b > 1 and d - c > 1:
            yield "quartet", (edge_code(a, b), edge_code(a, c), edge_code(a, d))
    for a, b, c in itertools.combinations(sites, 3):
        if b - a <= 1 or c - b <= 1:
            continue
        remaining = [site for site in sites if site not in (a, b, c)]
        triple = (edge_code(a, b), edge_code(a, c))
        for i, j in itertools.combinations(remaining, 2):
            if j - i > 1:
                yield "triple_and_pair", triple + (edge_code(i, j),)
    for six in itertools.combinations(sites, 6):
        for (a, b), (c, d), (e, f) in SIX_PAIRINGS:
            i, j, k, l, m, n = six[a], six[b], six[c], six[d], six[e], six[f]
            if j - i > 1 and l - k > 1 and n - m > 1:
                yield "three_pairs", (edge_code(i, j), edge_code(k, l), edge_code(m, n))


def shape_sizes(width, excess):
    if excess == 1:
        return {"pair": math.comb(width, 2) - (width - 1)}
    assert excess == 3
    pairs_among_leftovers = math.comb(width - 3, 2) - (width - 1) + 6
    return {
        "quartet": math.comb(width - 3, 4),
        "triple_and_pair": math.comb(width - 2, 3) * pairs_among_leftovers - 2 * math.comb(width - 3, 2),
        "three_pairs": sum(
            (-1) ** hits * math.comb(width - hits, hits)
            * math.comb(width - 2 * hits, 6 - 2 * hits) * (15, 3, 1, 1)[hits]
            for hits in range(4)
        ),
    }


class CapacityIndex:
    """Check all equality edges and count letters at the first glyph positions."""

    def __init__(self, windows, width, excess):
        candidates = [
            text for text in windows
            if sum(max(amount - 3, 0) for amount in Counter(text).values()) <= excess
        ]
        alphabet = "".join(sorted(set("".join(candidates))))
        self.equal = {}
        self.capacity = {}
        size = (len(candidates) + 7) // 8
        all_rows = (1 << len(candidates)) - 1
        positions = {a: [bytearray(size) for _ in range(width)] for a in alphabet}
        require = {a: [bytearray(size) for _ in range(excess)] for a in alphabet}
        for index, text in enumerate(candidates):
            cell, bit = index // 8, 1 << (index % 8)
            for site, a in enumerate(text):
                positions[a][site][cell] |= bit
            for a, count in Counter(text).items():
                if count > 3:
                    require[a][count - 4][cell] |= bit

        def to_masks(rows):
            return [int.from_bytes(row, "little") for row in rows]

        positions = {a: to_masks(row) for a, row in positions.items()}
        require = {a: to_masks(row) for a, row in require.items()}
        relevant = [a for a in alphabet if any(require[a])]
        for i, j in itertools.combinations(range(width), 2):
            matches = 0
            for a in alphabet:
                matches |= positions[a][i] & positions[a][j]
            self.equal[edge_code(i, j)] = matches
        for removed in itertools.combinations(range(width), excess):
            rejects = 0
            for a in relevant:
                hits = [all_rows] + [0] * excess
                for i, site in enumerate(removed, 1):
                    for threshold in range(i, 0, -1):
                        hits[threshold] |= hits[threshold - 1] & positions[a][site]
                for threshold, requiring in enumerate(require[a], 1):
                    rejects |= requiring & ~hits[threshold]
            self.capacity[removed] = all_rows & ~rejects

    def count(self, edges):
        removed = tuple(sorted(edge % EDGE_RADIX for edge in edges))
        remaining = self.capacity[removed]
        for edge in edges:
            remaining &= self.equal[edge]
        return POP_COUNT(remaining)


def validate_tiny():
    tested, assignments = 0, 0
    for width in range(6, 8):
        for excess in (1, 3):
            menu = list(universe(width, excess))
            actual = Counter(name for name, _ in menu)
            expected_shapes = {name: count for name, count in shape_sizes(width, excess).items() if count}
            assert actual == expected_shapes
            assert len({pattern_code(edges) for _, edges in menu}) == len(menu)
            words = ["".join(chars) for chars in itertools.product("AB", repeat=width)]
            index = CapacityIndex(words, width, excess)
            compatible = Counter()
            for word in words:
                expected = Counter()
                for tags in itertools.product(range(3), repeat=width):
                    assignments += 1
                    glyphs = tuple(zip(word, tags))
                    if len(set(glyphs)) != width - excess:
                        continue
                    if any(a == b for a, b in zip(glyphs, glyphs[1:])):
                        continue
                    edges = [
                        edge_code(glyphs.index(glyph), site) for site, glyph in enumerate(glyphs)
                        if glyphs.index(glyph) < site
                    ]
                    expected[pattern_code(edges)] += 1
                found = list(source_patterns(word, excess))
                assert len(dict(found)) == len(found) and dict(found) == expected
                assert independent_weight(word, excess) == sum(expected.values())
                compatible.update(expected.keys())
                tested += 1
            for _, edges in menu:
                assert index.count(edges) == compatible[pattern_code(edges)]
    return {"text_doses_checked": tested, "tag_assignments_checked": assignments}


def census(windows, independent_windows, source_counts, width, excess):
    started = time.monotonic()
    pattern_counts = Counter()
    masses = defaultdict(float)
    feasible = 0
    acceptance_totals = []
    for text in windows:
        if text in source_counts:
            events = list(source_patterns(text, excess))
            reaches_dose = sum(weight for _, weight in events)
            assert reaches_dose == independent_weight(text, excess)
            if reaches_dose:
                occurrences = source_counts[text]
                acceptance = cap_probability(reaches_dose, width)
                feasible += occurrences
                acceptance_totals.append(occurrences * acceptance)
                scale = occurrences * acceptance / reaches_dose
                for key, weight in events:
                    masses[key] += scale * weight
                    pattern_counts[key] += 1
        else:
            for key, _ in source_patterns(text, excess):
                pattern_counts[key] += 1
    stage1_seconds = time.monotonic() - started
    oracle = CapacityIndex(independent_windows, width, excess)
    names = shape_sizes(width, excess)
    by_shape = {name: Counter() for name in names}
    shape_mass = {name: 0.0 for name in names}
    mass_small = {name: 0.0 for name in names}
    positive_patterns = 0
    for name, edges in universe(width, excess):
        key = pattern_code(edges)
        expected = pattern_counts[key]
        computed = oracle.count(edges)
        assert expected == computed, (width, excess, name, edges, expected, computed)
        by_shape[name][computed] += 1
        positive_patterns += computed > 0
        mass = masses.get(key, 0.0)
        if mass:
            assert computed > 0
            shape_mass[name] += mass
            if eligible(computed):
                mass_small[name] += mass
    assert positive_patterns == len(pattern_counts)
    assert {name: sum(row.values()) for name, row in by_shape.items()} == names
    accepted = math.fsum(acceptance_totals)
    assert math.isclose(math.fsum(shape_mass.values()), accepted, rel_tol=1e-12)
    total_lines = sum(source_counts.values())
    summaries = {
        name: {
            "patterns": names[name],
            "empty": row[0],
            "1_to_10": sum(row[n] for n in range(1, 11)),
            "above_10": sum(count for n, count in row.items() if n > 10),
            "histogram": dict(sorted(row.items())),
            "accepted_shape_mass": shape_mass[name] / accepted,
        }
        for name, row in by_shape.items()
    }
    null = math.fsum(
        row["accepted_shape_mass"] * row["1_to_10"] / row["patterns"]
        for row in summaries.values()
    )
    null_empty = math.fsum(
        row["accepted_shape_mass"] * row["empty"] / row["patterns"]
        for row in summaries.values()
    )
    positive = math.fsum(mass_small.values()) / total_lines
    return {
        "source_lines": total_lines, "source_lines_possible": feasible,
        "distinct_source_texts_replayed_by_occupancy": len(source_counts),
        "patterns_audited": sum(names.values()), "feasible_candidate_patterns": positive_patterns,
        "expected_accepted_at_cap": accepted / total_lines,
        "expected_accepted_with_1_to_10": positive,
        "conditional_1_to_10_given_accepted": positive / (accepted / total_lines),
        "null_1_to_10": null,
        "null_empty": null_empty,
        "frozen_rule_passed": positive >= 0.75 and null <= 0.05,
        "shapes": summaries, "text_first_seconds": round(stage1_seconds, 6),
        "census_seconds": round(time.monotonic() - started, 6),
    }


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 3", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    start_utc, start = W012.utc(), time.monotonic()
    tiny = validate_tiny()
    inputs = {}
    tables = {}
    for language, path in W012.CORPORA.items():
        windows, sources, _ = book(language, path, inputs)
        independent = audit_book(language, ROOT / path, WIDTHS)
        assert sources == independent["sources"]
        tables[language] = {}
        for width, excess in DOSES:
            results = census(
                windows[width], independent["windows"][width],
                Counter(text for _, _, text in sources[width]), width, excess,
            )
            tables[language][width] = {"excess": excess, **results}
            print(language, width, results["expected_accepted_with_1_to_10"],
                  results["null_1_to_10"], results["census_seconds"], flush=True)
    receipt = {
        "work_item": "W072", "stage": "neighboring-doses",
        "started_utc": start_utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - start, 6),
        "command": "python3 -B scripts/work/W072/neighbors.py",
        "inputs": inputs, "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "census.py", HERE / "screen.py", HERE / "replay.py")},
        "proposal_cap": CAP, "tiny_controls": tiny, "books": tables,
    }
    output = ROOT / "results/work/W072/neighbors.json"
    output.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
