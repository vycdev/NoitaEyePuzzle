#!/usr/bin/env python3
"""Certify a minimum number of affected cells using disjoint literal contradictions."""

import itertools
import json
import time
from collections import Counter, defaultdict
from functools import lru_cache

from replay import physical_packet
from scan import CSV, JSON, RESULT, STARTS, WIDTHS, load_csv, spans
from variants import LABELS, VARIANTS, plant

LIMIT = 2


def bound(records):
    groups = defaultdict(Counter)
    for _, _, letter, glyph in records:
        groups[glyph][letter] += 1
    return sum(min(sum(counts.values()) // 2, sum(counts.values()) - max(counts.values()))
               for counts in groups.values())


def certificate(records):
    groups = defaultdict(lambda: defaultdict(list))
    for record in records:
        _, _, letter, value = record
        groups[value][letter].append(record)
    witnesses = []
    for group in groups.values():
        while len(group) > 1:
            biggest, second = sorted(group, key=lambda x: (-len(group[x]), x))[:2]
            witnesses.append((group[biggest].pop(), group[second].pop()))
            for letter in (biggest, second):
                if not group[letter]:
                    del group[letter]

    used = set()
    for (name, i, letter, a), (other, j, another, b) in witnesses:
        assert letter != another and a == b
        assert (name, i) not in used and (other, j) not in used and (name, i) != (other, j)
        used.update(((name, i), (other, j)))
    return witnesses


def equations(name, cells, text, start):
    return [(name, start + i, letter, cells[start + i]) for i, letter in enumerate(text)]


def local(name, cells, start, widths, source):
    return list(itertools.chain.from_iterable(
        equations(name, cells, text, field.start)
        for text, field in zip(source, spans(start, widths, source))
    ))


def local_replay(name, cells, start, widths, source):
    """Derive coordinates by subtracting span widths from the right edge."""
    remaining = start + sum(widths) + sum(map(len, source))
    fields = []
    u, v = widths
    for text, gap in zip(reversed(source), (0, v, u, 0)):
        left = remaining - len(text)
        fields.append([(name, j, letter, value)
                       for j, (letter, value) in enumerate(zip(text, cells[left:remaining]), left)])
        remaining = left - gap
    assert remaining == start
    return list(itertools.chain.from_iterable(reversed(fields)))


def scan(packet, source):
    counters = {field: Counter() for field in ("head", "greeting", "complete", "complete_fixed_starts")}
    best = {}
    near = defaultdict(list)

    def evaluate(field, placement, records):
        n = bound(records)
        recovered = certificate(records)
        assert len(recovered) == n
        counters[field][n] += 1
        if field not in best or n < len(best[field]["disjoint"]):
            best[field] = {"placement": placement, "disjoint": recovered}
        return n

    for name, cells in packet.items():
        for label, sequence in (("head", source[0]), ("greeting", source[-1])):
            for i in range(len(cells) - len(sequence) + 1):
                evaluate(label, (name, i), equations(name, cells, sequence, i))
        for start in range(len(cells) - sum(map(len, source)) - min(map(sum, WIDTHS)) + 1):
            for widths in WIDTHS:
                if start + sum(map(len, source)) + sum(widths) > len(cells):
                    continue
                rows = local(name, cells, start, widths, source)
                assert rows == local_replay(name, cells, start, widths, source)
                n = evaluate("complete", (name, start, widths), rows)
                if start in STARTS:
                    evaluate("complete_fixed_starts", (name, start, widths), rows)
                if n <= LIMIT:
                    near[start].append((name, widths, rows))

    pairs = Counter()
    unresolved = []
    for start, legs in near.items():
        for (a, u, left), (b, v, right) in itertools.combinations(legs, 2):
            if a == b or sum(u) == sum(v):
                continue
            n = bound(left + right)
            assert len(certificate(left + right)) == n
            pairs[n] += 1
            if n <= 2 * LIMIT:
                unresolved.append((start, (a, u), (b, v)))
    return dict(counts=counters, minimum_witnesses=best, surviving_local=sum(map(len, near.values())),
                paired_lower_bounds=pairs, undecided_pairs=unresolved)


def brute_force(records):
    @lru_cache(maxsize=None)
    def visit(remaining):
        if not remaining:
            return 0
        first, *rest = remaining
        best = visit(tuple(rest))
        for i, j in enumerate(rest):
            if records[first][2] != records[j][2] and records[first][3] == records[j][3]:
                best = max(best, 1 + visit(tuple(rest[:i] + rest[i + 1:])))
        return best
    return visit(tuple(range(len(records))))


def tiny_checks():
    n = 0
    for size in range(6):
        strings = list(itertools.product(range(2), repeat=size))
        for letters, glyphs in itertools.product(strings, repeat=2):
            rows = [("toy", i, str(letter), value) for i, (letter, value) in enumerate(zip(letters, glyphs))]
            assert bound(rows) == len(certificate(rows)) == brute_force(rows)
            n += 1
    return n


def controls():
    checked = []
    for i, source in enumerate(VARIANTS):
        for j, start in enumerate((4, 17)):
            packet, assignments, _ = plant(4 * i + j, source, start, 1)
            name, widths = assignments[0]
            rows = local(name, packet[name], start, widths, source)
            first = {}
            for k, row in enumerate(rows):
                first.setdefault(row[2], k)
            selected = list(first.values())[:6]
            assert len(selected) == 6 and bound(rows) == 0
            counts = [0]
            cells = list(packet[name])
            for n, (recipient, donor) in enumerate(zip(selected[::2], selected[1::2]), 1):
                cells[rows[recipient][1]] = rows[donor][3]
                altered = local_replay(name, cells, start, widths, source)
                assert bound(altered) == len(certificate(altered)) == n
                counts.append(n)
            checked.append(dict(case=4 * i + j, bounds=counts))
    return checked


def main():
    before = time.monotonic()
    report = {"tiny_checks": tiny_checks(), "controls": controls()}
    packet, frame = physical_packet(JSON, CSV)
    assert packet == load_csv()
    report["eye"] = {name: scan(packet, source) for name, source in zip(LABELS, VARIANTS)}
    report["frame"] = frame
    report["seconds"] = time.monotonic() - before
    RESULT.with_name("conflicts.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({name: row["counts"] for name, row in report["eye"].items()}, indent=2))


if __name__ == "__main__":
    main()
