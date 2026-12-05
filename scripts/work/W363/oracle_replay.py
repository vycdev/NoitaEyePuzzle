"""Independent first-position mass aggregation and exact oracle replay."""

from collections import defaultdict, Counter
from fractions import Fraction
from itertools import permutations
import math
import time

from corpus import MODES, SECTIONS, SOURCES, book_bytes, read_json
from replay import alternate_starts, replay_book, replay_shape, densify
from run import RESULTS, pin, save, utc


def source_rows(source):
    book = replay_book(source, book_bytes(source))
    total = sum(len(text) for text in book.values())
    root_book = {}
    before = 0
    for i, text in book.items():
        if source == "KIVI" or i in SECTIONS:
            anchors = [(lo, hi) for _, lo, hi in alternate_starts(i, text)
                       if source != "KIVI" or before + lo >= 2 * total // 3]
            if anchors:
                root_book[i] = anchors
        before += len(text)
    return book, root_book


def first_position(body):
    first = {ch: i for i, ch in reversed(list(enumerate(body)))}
    return bytes(first[ch] for ch in body)


def merge_masses(rows, width, observation):
    masses = defaultdict(int)
    uniform = Counter()
    for coded, unit in rows:
        sample = coded[:width]
        if observation == "full":
            key = sample
        elif observation == "distinct":
            key = len(set(sample))
        elif observation == "multiplicity":
            key = tuple(sorted(sample.count(ch) for ch in set(sample)))
        else:
            key = bytes(sum(densify(replay_shape(sample)), []))
        masses[key] += unit
        uniform[key] += 1
    return masses, uniform


def tiny_example():
    counts = []
    for alphabet in ("ABC", "ABCD"):
        law = Counter()
        for labels in permutations(range(1, 6), len(alphabet)):
            mapping = dict(zip(alphabet, labels))
            law[tuple(mapping[ch] for ch in "ABA")] += 1
        assert len(law) == 20
        total = sum(law.values())
        assert all(Fraction(freq, total) == Fraction(1, 20) for freq in law.values())
        counts.append(total)
    return counts


def id_replay(en, other, en_den, other_den, en_size, other_size):
    # Independently exploit that a unique maximum is above all k-1 other labels.
    total = Fraction(0)
    for k in set(en) | set(other):
        for label in range(k, max(en_size, other_size) + 1):
            values = []
            for table, n, size in ((en, en_den, en_size), (other, other_den, other_size)):
                if label > size or k > size:
                    values.append(Fraction(0))
                else:
                    prob = Fraction(k, size)
                    for i in range(k - 1):
                        prob *= Fraction(label - 1 - i, size - 1 - i)
                    values.append(prob * Fraction(table.get(k, 0), n))
            total += abs(values[0] - values[1])
    return Fraction(1, 2) + total / 4


def replay_census():
    began = time.monotonic()
    reference = read_json(RESULTS / "oracle.json")
    material = {source: source_rows(source) for source in SOURCES}
    normalizers, numerators, sizes = {}, {}, {}
    for source, (book, starts) in material.items():
        assert reference["roots_by_section"][source] == {str(i): len(pos) for i, pos in starts.items()}
        count = sum(map(len, starts.values()))
        assert reference["roots_total"][source] == count
        probabilities = {
            i: Fraction(1, count) if source == "KIVI"
            else Fraction(4 if i in range(26, 47) else 3, 96 * len(pos))
            for i, pos in starts.items()
        }
        # The producer's denominator can be a multiple of the reduced denominator.
        denominator = count if source == "KIVI" else 96 * math.lcm(*map(len, starts.values()))
        normalizers[source] = (denominator, count)
        numerators[source] = {i: int(freq * denominator) for i, freq in probabilities.items()}
        assert sum(len(pos) * numerators[source][i] for i, pos in starts.items()) == denominator
        sizes[source] = len({c for text in book.values() for c in text if c.isalpha()})
    comparisons, raw_ids = 0, 0
    for mode in MODES:
        bank = {}
        for source, (book, starts) in material.items():
            bank[source] = []
            for i, windows in starts.items():
                for lo, hi in windows:
                    shown = book[i][lo:hi]
                    if mode == "unspaced":
                        shown = "".join(c for c in shown if c.isalpha())
                    bank[source].append((first_position(shown[:50]), numerators[source][i]))
        for width_text, groups in reference["shape_ceilings"][mode].items():
            width = int(width_text)
            for family, priors in groups.items():
                tables = {source: merge_masses(bank[source], width, family) for source in SOURCES}
                for prior, arms in priors.items():
                    index = int(prior == "uniform")
                    en = tables["EN"][index]
                    en_den = normalizers["EN"][index]
                    for source, receipt in arms.items():
                        other = tables[source][index]
                        other_den = normalizers[source][index]
                        overlapping = [(key, min(en[key] * other_den, other[key] * en_den))
                                       for key in en if key in other]
                        miss = sum(amount for key, amount in overlapping)
                        whole = 2 * en_den * other_den
                        assert [whole - miss, whole] == [int(receipt[key]) for key in ("accuracy_num", "accuracy_den")]
                        assert receipt["shared"] == len(overlapping)
                        assert receipt["support"] == [len(en), len(other)]
                        assert receipt["shared_mass"] == [
                            sum(en[key] for key, _ in overlapping) / en_den,
                            sum(other[key] for key, _ in overlapping) / other_den,
                        ]
                        if family == "distinct" and prior == "quota":
                            extra = int(mode == "spaced")
                            value = id_replay(en, other, en_den, other_den,
                                              sizes["EN"] + extra, sizes[source] + extra)
                            assert value == Fraction(reference["raw_id_max_plus_count"][mode][width_text][source]["ratio"])
                            raw_ids += 1
                        comparisons += 1
    save(RESULTS / "oracle_replay.json", {
        "utc": utc(), "seconds": time.monotonic() - began,
        "matched_ceiling_cells": comparisons, "matched_numeric_side_channel": raw_ids,
        "common_namespace_tiny_maps": tiny_example(),
        "oracle_receipt": pin(RESULTS / "oracle.json"),
    })


if __name__ == "__main__":
    replay_census()
